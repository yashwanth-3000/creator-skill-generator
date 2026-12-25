import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/site";

export default function sitemap(): MetadataRoute.Sitemap {
  return ["", "/install", "/guides/make-ai-write-like-you", "/guides/youtube-channel-to-skill", "/about"].map((path) => ({
    url: `${SITE_URL}${path}`,
  }));
}
