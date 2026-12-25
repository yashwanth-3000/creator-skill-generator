import type { Metadata } from "next";
import { AppFrame } from "@/components/product/app-frame";
import { CreateSkillWizard } from "@/components/product/create-skill-wizard";

export const metadata: Metadata = {
  title: "Hosted skill generator",
  description: "Generate a skill bundle from raw content, a Twitter/X account, or YouTube videos.",
  robots: { index: false },
};

export default function CreateNewSkillPage() {
  return (
    <AppFrame currentPage="create">
      <CreateSkillWizard />
    </AppFrame>
  );
}
