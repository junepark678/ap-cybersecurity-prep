// The Section II workspace (#92, S8): sources beside the lettered parts and their response boxes, and the model and
// window view state it draws from.
export { Workspace, type WorkspaceProps } from './Workspace';
export { ALL_SOURCES, knownTab, moveTab, partAtScroll, sourceTabs, workspaceContent, workspaceState,
  type PartView, type PromptView, type SourceView, type WorkspaceContent, type WorkspaceState } from './model';
export { createWorkspaceView, type PaneOffsets, type WorkspaceView } from './view-state';
