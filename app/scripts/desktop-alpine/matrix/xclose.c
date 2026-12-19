/* Launch-matrix helper (#132), never shipped: asks the first viewable
 * top-level window with the given title to close, the way a window manager's
 * close button does (WM_DELETE_WINDOW), or prints the window's size with -q.
 * usage: xclose [-q] <title>; exit 0 when the window was found. */
#include <X11/Xlib.h>
#include <stdio.h>
#include <string.h>

static Window find(Display *d, Window w, const char *title, int depth, XWindowAttributes *out) {
  char *name = NULL;
  XWindowAttributes a;
  if (XGetWindowAttributes(d, w, &a) && a.map_state == IsViewable && XFetchName(d, w, &name) && name &&
      !strcmp(name, title) && a.width > 200) {
    *out = a;
    return w;
  }
  if (depth > 3) return 0;
  Window root, parent, *children = NULL;
  unsigned count = 0;
  if (!XQueryTree(d, w, &root, &parent, &children, &count)) return 0;
  for (unsigned i = 0; i < count; i++) {
    Window hit = find(d, children[i], title, depth + 1, out);
    if (hit) return hit;
  }
  return 0;
}

int main(int argc, char **argv) {
  int query = argc > 2 && !strcmp(argv[1], "-q");
  if (argc != (query ? 3 : 2)) return 2;
  Display *d = XOpenDisplay(NULL);
  if (!d) return 3;
  XWindowAttributes a;
  Window w = find(d, DefaultRootWindow(d), argv[argc - 1], 0, &a);
  if (!w) return 1;
  printf("0x%lx %dx%d+%d+%d\n", w, a.width, a.height, a.x, a.y);
  if (query) return 0;
  XEvent e;
  memset(&e, 0, sizeof e);
  e.xclient.type = ClientMessage;
  e.xclient.window = w;
  e.xclient.message_type = XInternAtom(d, "WM_PROTOCOLS", False);
  e.xclient.format = 32;
  e.xclient.data.l[0] = (long) XInternAtom(d, "WM_DELETE_WINDOW", False);
  XSendEvent(d, w, False, 0, &e);
  XSync(d, False);
  return 0;
}
