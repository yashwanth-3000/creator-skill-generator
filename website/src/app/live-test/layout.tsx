import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Hosted generator test page",
  robots: { index: false },
};

export default function LiveTestLayout({ children }: { children: React.ReactNode }) {
  return children;
}
