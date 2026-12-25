import type { Metadata } from "next";
import { AppFrame } from "@/components/product/app-frame";
import { SkillDetail } from "@/components/product/skill-detail";
import styles from "../../product-page.module.css";

type SkillDetailPageProps = {
  params: Promise<{ skillName: string }>;
};

export async function generateMetadata(
  { params }: SkillDetailPageProps,
): Promise<Metadata> {
  const { skillName } = await params;

  return {
    title: skillName,
    robots: { index: false },
    description: `Inspect files, downloads, and bundle status for ${skillName}.`,
  };
}

export default async function SkillDetailPage({ params }: SkillDetailPageProps) {
  const { skillName } = await params;

  return (
    <AppFrame currentPage="skills">
      <div className={styles.page}>
        <section className={styles.content}>
          <SkillDetail skillName={skillName} />
        </section>
      </div>
    </AppFrame>
  );
}
