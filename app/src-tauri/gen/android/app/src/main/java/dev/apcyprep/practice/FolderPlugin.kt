package dev.apcyprep.practice

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.DocumentsContract
import android.provider.DocumentsContract.Document
import android.provider.Settings
import android.system.ErrnoException
import android.system.OsConstants
import android.view.WindowManager
import android.webkit.MimeTypeMap
import android.webkit.WebView
import androidx.activity.result.ActivityResult
import app.tauri.annotation.ActivityCallback
import app.tauri.annotation.Command
import app.tauri.annotation.InvokeArg
import app.tauri.annotation.TauriPlugin
import app.tauri.plugin.Invoke
import app.tauri.plugin.JSArray
import app.tauri.plugin.JSObject
import app.tauri.plugin.Plugin
import java.io.File
import java.io.FileNotFoundException
import java.io.IOException
import java.util.concurrent.Executors

/** Android's own provider. Its document ids are paths, such as `primary:Documents/apcy-sync`. */
private const val STORAGE = "com.android.externalstorage.documents"
private const val GRANT = Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION

@InvokeArg
class ReleaseArgs {
  var keep: String? = null
}

@InvokeArg
class TreeArgs {
  lateinit var tree: String
  var id: String? = null
}

@InvokeArg
class OpenArgs {
  lateinit var tree: String
  lateinit var id: String
  lateinit var mode: String
}

@InvokeArg
class OpenAtArgs {
  lateinit var tree: String
  lateinit var path: String
}

@InvokeArg
class CreateArgs {
  lateinit var tree: String
  var parent: String? = null
  lateinit var name: String
  var dir: Boolean = false
}

@InvokeArg
class RemoveArgs {
  lateinit var tree: String
  lateinit var id: String
}

@InvokeArg
class AwakeArgs {
  var on: Boolean = false
}

/**
 * The system's side of the sync folder (ADR 0010 section 3.7): the folder picker, the grant it gives, and the
 * documents below it. What a path means and what a write may do is decided in `trainer/folder_android.rs`, which calls
 * these from Rust only. The page cannot: no capability grants a command of this plugin.
 */
@TauriPlugin
class FolderPlugin(private val activity: Activity) : Plugin(activity) {
  // Commands arrive on the UI thread, and a provider may take a while.
  private val executor = Executors.newCachedThreadPool()
  private val resolver get() = activity.contentResolver

  private fun answer(invoke: Invoke, work: () -> JSObject) {
    executor.execute {
      try {
        invoke.resolve(work())
      } catch (e: Exception) {
        invoke.reject(e.toString(), codeOf(e))
      }
    }
  }

  private fun codeOf(e: Exception): String {
    val errno = generateSequence<Throwable>(e) { it.cause }.filterIsInstance<ErrnoException>().firstOrNull()?.errno
    val text = e.message.orEmpty()
    return when {
      errno == OsConstants.ENOSPC || errno == OsConstants.EDQUOT || "ENOSPC" in text -> "no-space"
      errno == OsConstants.EROFS || "EROFS" in text -> "read-only"
      e is SecurityException || errno == OsConstants.EACCES || "EACCES" in text -> "no-permission"
      // A provider reports a document that is gone either way.
      e is FileNotFoundException || "FileNotFoundException" in text -> "missing"
      else -> "io"
    }
  }

  private fun document(tree: Uri, id: String?): Uri =
    DocumentsContract.buildDocumentUriUsingTree(tree, id ?: DocumentsContract.getTreeDocumentId(tree))

  /** The first row of `uri` through `read`, or null when the provider has none. */
  private fun <T> row(uri: Uri, vararg columns: String, read: (android.database.Cursor) -> T): T? =
    resolver.query(uri, arrayOf(*columns), null, null, null)?.use { if (it.moveToFirst()) read(it) else null }

  private fun nameOf(uri: Uri): String? = row(uri, Document.COLUMN_DISPLAY_NAME) { it.getString(0) }

  /** The folder's path on its storage for Android's own provider, such as `Documents/apcy-sync`; its name elsewhere. */
  private fun label(tree: Uri): String {
    if (tree.authority == STORAGE) {
      val path = DocumentsContract.getTreeDocumentId(tree).substringAfter(':')
      if (path.isNotEmpty()) return path
    }
    return nameOf(document(tree, null)) ?: DocumentsContract.getTreeDocumentId(tree)
  }

  /**
   * Whether a folder without a grant was deleted, as far as can be told. Android takes the grant back when its own
   * files app deletes the folder. An app may see that a folder is there without a grant; where it does not see the one
   * above either, or on another storage, this says nothing.
   */
  @Suppress("DEPRECATION")
  private fun gone(tree: Uri): Boolean {
    val id = DocumentsContract.getTreeDocumentId(tree)
    if (tree.authority != STORAGE || !id.startsWith("primary:")) return false
    val folder = File(Environment.getExternalStorageDirectory(), id.substringAfter(':'))
    return !folder.exists() && folder.parentFile?.exists() == true
  }

  private fun releaseAllBut(keep: Uri?) {
    for (held in resolver.persistedUriPermissions) {
      if (held.uri == keep) continue
      val read = if (held.isReadPermission) Intent.FLAG_GRANT_READ_URI_PERMISSION else 0
      val write = if (held.isWritePermission) Intent.FLAG_GRANT_WRITE_URI_PERMISSION else 0
      resolver.releasePersistableUriPermission(held.uri, read or write)
    }
  }

  @Command
  fun pick(invoke: Invoke) {
    val intent = Intent(Intent.ACTION_OPEN_DOCUMENT_TREE)
      .addFlags(GRANT or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
    startActivityForResult(invoke, intent, "picked")
  }

  /** Without a `uri` the learner left the picker, and nothing has changed. */
  @ActivityCallback
  fun picked(invoke: Invoke, result: ActivityResult) {
    val uri = result.data?.data
    if (result.resultCode != Activity.RESULT_OK || uri == null) {
      invoke.resolve(JSObject())
      return
    }
    // The old grant stays until Rust has remembered this folder, and asks for it with `release`.
    answer(invoke) {
      resolver.takePersistableUriPermission(uri, GRANT)
      JSObject().put("uri", uri.toString()).put("label", label(uri))
    }
  }

  /** Gives back every grant but the one for `keep`. */
  @Command
  fun release(invoke: Invoke) {
    val keep = invoke.parseArgs(ReleaseArgs::class.java).keep
    answer(invoke) {
      releaseAllBut(keep?.let(Uri::parse))
      JSObject()
    }
  }

  @Command
  fun stat(invoke: Invoke) {
    val args = invoke.parseArgs(TreeArgs::class.java)
    answer(invoke) {
      val tree = Uri.parse(args.tree)
      val held = resolver.persistedUriPermissions.firstOrNull { it.uri == tree }
      val state = if (held == null || !held.isReadPermission) {
        if (gone(tree)) "missing" else "no-permission"
      } else {
        val flags = try {
          row(document(tree, null), Document.COLUMN_MIME_TYPE, Document.COLUMN_FLAGS) {
            if (it.getString(0) == Document.MIME_TYPE_DIR) it.getInt(1) else null
          }
        } catch (e: Exception) {
          if (codeOf(e) != "missing") throw e
          null
        }
        when {
          flags == null -> "missing"
          !held.isWritePermission || flags and Document.FLAG_DIR_SUPPORTS_CREATE == 0 -> "read-only"
          else -> "ready"
        }
      }
      JSObject().put("state", state)
    }
  }

  @Command
  fun children(invoke: Invoke) {
    val args = invoke.parseArgs(TreeArgs::class.java)
    answer(invoke) {
      val tree = Uri.parse(args.tree)
      val uri = DocumentsContract.buildChildDocumentsUriUsingTree(
        tree, args.id ?: DocumentsContract.getTreeDocumentId(tree),
      )
      val columns = arrayOf(
        Document.COLUMN_DOCUMENT_ID, Document.COLUMN_DISPLAY_NAME, Document.COLUMN_MIME_TYPE,
        Document.COLUMN_SIZE, Document.COLUMN_LAST_MODIFIED,
      )
      val nodes = JSArray()
      val cursor = resolver.query(uri, columns, null, null, null)
        ?: throw FileNotFoundException("the directory is not there")
      cursor.use {
        while (it.moveToNext()) {
          nodes.put(
            JSObject()
              .put("id", it.getString(0))
              .put("name", it.getString(1))
              .put("dir", it.getString(2) == Document.MIME_TYPE_DIR)
              .put("size", it.getLong(3))
              .put("mtime", it.getLong(4)),
          )
        }
      }
      JSObject().put("nodes", nodes)
    }
  }

  /** Detaches a descriptor, which the caller then owns. */
  private fun descriptor(uri: Uri, mode: String): JSObject {
    val descriptor = resolver.openFileDescriptor(uri, mode)
      ?: throw FileNotFoundException("the provider opened nothing")
    return JSObject().put("fd", descriptor.detachFd())
  }

  @Command
  fun open(invoke: Invoke) {
    val args = invoke.parseArgs(OpenArgs::class.java)
    answer(invoke) { descriptor(document(Uri.parse(args.tree), args.id), args.mode) }
  }

  /** The file that is at a path below the tree now, for reading. Without an `fd` the provider's ids are not paths. */
  @Command
  fun openAt(invoke: Invoke) {
    val args = invoke.parseArgs(OpenAtArgs::class.java)
    answer(invoke) {
      val tree = Uri.parse(args.tree)
      val root = DocumentsContract.getTreeDocumentId(tree)
      if (tree.authority != STORAGE) {
        JSObject()
      } else {
        descriptor(document(tree, if (root.endsWith(':')) root + args.path else "$root/${args.path}"), "r")
      }
    }
  }

  @Command
  fun create(invoke: Invoke) {
    val args = invoke.parseArgs(CreateArgs::class.java)
    answer(invoke) {
      // With the type Android gives the extension, a provider keeps the name as it is.
      val type = if (args.dir) {
        Document.MIME_TYPE_DIR
      } else {
        MimeTypeMap.getSingleton().getMimeTypeFromExtension(args.name.substringAfterLast('.'))
          ?: "application/octet-stream"
      }
      val parent = document(Uri.parse(args.tree), args.parent)
      val made = DocumentsContract.createDocument(resolver, parent, type, args.name)
        ?: throw FileNotFoundException("the provider created nothing")
      // Rust takes back a document under another name. One with no name it could not even be told about.
      val name = runCatching { nameOf(made) }.getOrNull() ?: run {
        DocumentsContract.deleteDocument(resolver, made)
        throw IOException("the new document has no name")
      }
      JSObject()
        .put("id", DocumentsContract.getDocumentId(made))
        .put("name", name)
        .put("dir", args.dir)
    }
  }

  /** For Rust, only for a document `create` just made under another name. */
  @Command
  fun remove(invoke: Invoke) {
    val args = invoke.parseArgs(RemoveArgs::class.java)
    answer(invoke) {
      DocumentsContract.deleteDocument(resolver, document(Uri.parse(args.tree), args.id))
      JSObject()
    }
  }

  @Command
  fun device(invoke: Invoke) = answer(invoke) {
    val name = Settings.Global.getString(resolver, Settings.Global.DEVICE_NAME)?.trim()
    JSObject()
      .put("name", if (name.isNullOrEmpty()) Build.MODEL else name)
      .put("webview", WebView.getCurrentWebViewPackage()?.versionName.orEmpty())
  }

  @Command
  fun keepAwake(invoke: Invoke) {
    val on = invoke.parseArgs(AwakeArgs::class.java).on
    activity.runOnUiThread {
      val flag = WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
      if (on) activity.window.addFlags(flag) else activity.window.clearFlags(flag)
      invoke.resolve(JSObject())
    }
  }
}
