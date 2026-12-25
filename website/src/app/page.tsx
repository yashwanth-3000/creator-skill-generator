import { JsonLd } from "@/components/json-ld";
import { REPO_URL, SITE_DESCRIPTION, SITE_NAME, SITE_URL } from "@/lib/site";
import { HomePage } from "./home-page";

const structuredData = {
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "WebSite", name: SITE_NAME, url: SITE_URL },
    {
      "@type": "SoftwareApplication",
      name: SITE_NAME,
      description: SITE_DESCRIPTION,
      url: SITE_URL,
      downloadUrl: REPO_URL,
      softwareVersion: "2.0.0",
      applicationCategory: "DeveloperApplication",
      operatingSystem: "macOS, Windows, Linux",
      softwareRequirements: "An AI agent that supports Agent Skills. Python 3.9 or later.",
      offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
      author: { "@type": "Person", name: "Yashwanth Krishna", url: "https://github.com/yashwanth-3000" },
    },
  ],
};

export default function Page() {
  return (
    <>
      <JsonLd data={structuredData} />
      <HomePage />
    </>
  );
}
