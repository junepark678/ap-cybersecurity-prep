// How a data script gets into the page. Apart from the loaders, so that the Trainer's build takes no exam code with it (#526).

/** The two things loading needs from the page, so tests can supply both without a DOM. */
export interface ScriptEnvironment {
  /** Inject a classic script; resolves when it fires `load` and rejects when it fires `error`. */
  inject(path: string): Promise<void>;
  /** The object data scripts register on (`APCY_DATA`). */
  registry: Record<string, unknown>;
}

export function browserScriptEnvironment(
  doc: Document = document, win: { APCY_DATA?: Record<string, unknown> } = window
): ScriptEnvironment {
  const registry = (win.APCY_DATA ??= {});
  return {
    registry,
    inject: (path) => new Promise<void>((resolve, reject) => {
      const script = doc.createElement('script');
      script.src = path;
      script.onload = () => { script.remove(); resolve(); };
      script.onerror = () => { script.remove(); reject(new Error(path)); };
      doc.head.append(script);
    })
  };
}
