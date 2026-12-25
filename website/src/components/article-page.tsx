import type { ReactNode } from "react";
import { SiteHeader, type CurrentPage } from "@/components/site-header";
import styles from "./article-page.module.css";

type ArticlePageProps = {
  title: string;
  lead: string;
  currentPage?: CurrentPage;
  children: ReactNode;
};

export function ArticlePage({ title, lead, currentPage, children }: ArticlePageProps) {
  return (
    <div className={styles.page}>
      <SiteHeader currentPage={currentPage} />
      <main className={styles.main}>
        <h1>{title}</h1>
        <p className={styles.lead}>{lead}</p>
        <div className={styles.body}>{children}</div>
      </main>
    </div>
  );
}
