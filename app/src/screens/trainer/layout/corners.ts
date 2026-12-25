import { createContext, type VNode } from 'preact';

/** On a narrow window the page's heading row holds the way Home and Settings, which the side column holds on a wide one. */
export const Corners = createContext<{ home?: VNode; settings?: VNode }>({});
