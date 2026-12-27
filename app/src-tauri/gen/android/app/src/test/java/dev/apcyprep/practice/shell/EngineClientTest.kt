package dev.apcyprep.practice.shell

import android.webkit.WebViewClient
import java.lang.reflect.Method
import java.lang.reflect.Modifier
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** The client that stands in front of Wry's (#706) passes on all that Wry's answers, also after Wry has changed. */
class EngineClientTest {
  private fun said(method: Method) = "${method.name}(${method.parameterTypes.joinToString { it.name }})"

  @Test
  fun `everything that Wry's client answers goes to it, and a renderer that is gone is answered here`() {
    // The client as this build has it: Tauri writes it into the app when it builds.
    val theirs = Class.forName("dev.apcyprep.practice.RustWebViewClient", false, javaClass.classLoader)
    val asked = WebViewClient::class.java.methods.map(::said).toSet()
    val answered = theirs.declaredMethods.filter { Modifier.isPublic(it.modifiers) }.map(::said).filter { it in asked }.toSet()
    val passed = EngineClient::class.java.declaredMethods.map(::said).toSet()
    assertTrue("Wry's client answers something", answered.size >= 6)
    assertEquals("not passed on to Wry's client", emptySet<String>(), answered - passed)
    assertEquals(setOf("onRenderProcessGone(android.webkit.WebView, android.webkit.RenderProcessGoneDetail)"), passed - answered)
  }
}
