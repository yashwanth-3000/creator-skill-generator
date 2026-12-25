"use client";

import { useState } from "react";
import styles from "./command.module.css";

export function Command({ children, label }: { children: string; label: string }) {
  const [status, setStatus] = useState<"idle" | "copied" | "failed">("idle");

  async function copy() {
    try {
      await navigator.clipboard.writeText(children);
      setStatus("copied");
    } catch {
      setStatus("failed");
    }
    setTimeout(() => setStatus("idle"), 2000);
  }

  return (
    <div className={styles.command}>
      <pre tabIndex={0} aria-label={label}>
        <code>{children}</code>
      </pre>
      <button type="button" onClick={copy} aria-label={`Copy: ${label}`}>
        <span aria-live="polite">
          {status === "copied" ? "Copied" : status === "failed" ? "Select and copy" : "Copy"}
        </span>
      </button>
    </div>
  );
}
