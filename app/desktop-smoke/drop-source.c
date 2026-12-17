// Test-only GTK link source for the private Xvfb display. The drag must start
// outside the webview for WebKit's default action to be document navigation.
#include <stdlib.h>
#include <string.h>
#include <gtk/gtk.h>
#include <gdk/gdkx.h>
#include <X11/extensions/XTest.h>

static int x, y;
static gboolean supplied, released, failed;

static void provide_link(GtkWidget *widget, GdkDragContext *context,
                         GtkSelectionData *data, guint info, guint time,
                         gpointer url) {
    // GTK's browser link target carries a URL and a label separated by LF.
    // Offering text/uri-list directly gave only a hover in the webview.
    gchar *link = g_strdup_printf("%s\nSmoke link", (char *)url);
    gtk_selection_data_set(data, gtk_selection_data_get_target(data), 8,
                           (const guchar *)link, strlen(link));
    g_free(link);
    supplied = TRUE;
}

static gboolean drag_failed(GtkWidget *widget, GdkDragContext *context,
                            GtkDragResult result, gpointer unused) {
    g_printerr("GTK drag failed (%d)\n", result);
    failed = TRUE;
    return FALSE;
}

// Give GTK time to cross the drag threshold inside the source, then WebKit
// several positions over the destination before releasing the button.
static gboolean move_pointer(gpointer unused) {
    static int step;
    Display *display = GDK_DISPLAY_XDISPLAY(gdk_display_get_default());
    switch (step++) {
    case 0: XTestFakeMotionEvent(display, -1, 30, 30, 0); break;
    case 1: XTestFakeButtonEvent(display, 1, True, 0); break;
    case 2: XTestFakeMotionEvent(display, -1, 64, 30, 0); break;
    case 3: XTestFakeMotionEvent(display, -1, x - 60, y, 0); break;
    case 4: XTestFakeMotionEvent(display, -1, x - 20, y, 0); break;
    case 5: XTestFakeMotionEvent(display, -1, x - 5, y, 0); break;
    case 6: XTestFakeMotionEvent(display, -1, x, y, 0); break;
    case 9: // Allow the last dragover to finish before button-up.
        XTestFakeButtonEvent(display, 1, False, 0);
        released = TRUE;
        break;
    }
    XFlush(display);
    return !released;
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    gtk_init(NULL, NULL);
    x = atoi(argv[1]);
    y = atoi(argv[2]);
    Display *display = GDK_DISPLAY_XDISPLAY(gdk_display_get_default());
    int event, error, major, minor;
    if (!XTestQueryExtension(display, &event, &error, &major, &minor)) {
        g_printerr("XTEST is required for external drops\n");
        return 2;
    }

    GtkWidget *window = gtk_window_new(GTK_WINDOW_POPUP);
    gtk_window_move(GTK_WINDOW(window), 0, 0);
    gtk_window_set_default_size(GTK_WINDOW(window), 100, 80);
    GtkWidget *source = gtk_event_box_new();
    gtk_container_add(GTK_CONTAINER(window), source);
    GtkTargetEntry target = {"_NETSCAPE_URL", 0, 0};
    gtk_drag_source_set(source, GDK_BUTTON1_MASK, &target, 1, GDK_ACTION_COPY);
    g_signal_connect(source, "drag-data-get", G_CALLBACK(provide_link), argv[3]);
    g_signal_connect(source, "drag-failed", G_CALLBACK(drag_failed), NULL);
    g_signal_connect(source, "drag-end", G_CALLBACK(gtk_main_quit), NULL);
    gtk_widget_show_all(window);
    g_timeout_add(80, move_pointer, NULL);
    gtk_main();
    if (!released) {
        XTestFakeButtonEvent(display, 1, False, 0);
        XSync(display, False);
    }
    return supplied && released && !failed ? 0 : 1;
}
