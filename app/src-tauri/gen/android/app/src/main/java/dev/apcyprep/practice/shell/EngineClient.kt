package dev.apcyprep.practice.shell

import android.graphics.Bitmap
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient

/**
 * Wry's client of the web view, and the one thing it leaves out: the renderer of the web view is gone, crashed or
 * taken by the system for its memory. Left unanswered that ends the app, whatever it shows (#706). Everything that
 * Wry's client answers goes to it as it came: `EngineClientTest` holds that against the client that is built.
 */
class EngineClient(private val wry: WebViewClient, private val gone: () -> Unit) : WebViewClient() {
  override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? = wry.shouldInterceptRequest(view, request)

  override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean = wry.shouldOverrideUrlLoading(view, request)

  override fun onPageStarted(view: WebView, url: String, favicon: Bitmap?) = wry.onPageStarted(view, url, favicon)

  override fun doUpdateVisitedHistory(view: WebView, url: String, isReload: Boolean) = wry.doUpdateVisitedHistory(view, url, isReload)

  override fun onPageFinished(view: WebView, url: String) = wry.onPageFinished(view, url)

  override fun onReceivedError(view: WebView, request: WebResourceRequest, error: WebResourceError) = wry.onReceivedError(view, request, error)

  /** True: the app goes on, and `gone` says how. The web view itself can do nothing any more. */
  override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
    gone()
    return true
  }
}
