import Link from "next/link";
import { Command } from "@/components/command";
import { INSTALL, REPO_URL } from "@/lib/site";
import styles from "./hosted-notice.module.css";

/** Shown on the hosted generator pages when their server cannot be reached. */
export function HostedNotice() {
  return (
    <section className={styles.notice} role="status">
      <h2>The hosted generator is offline</h2>
      <p>
        You do not need it. Install the skill and your own agent does the work, with no account or API key from us.
      </p>
      <Command label="Install the skill">{INSTALL.any}</Command>
      <p>
        <Link href="/install">See all install options</Link>, or{" "}
        <a href={`${REPO_URL}/tree/main/backend`}>run this web app yourself</a>.
      </p>
    </section>
  );
}
