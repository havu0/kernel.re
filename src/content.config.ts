import { existsSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

const articleText = z.object({
  title: z.string(),
  description: z.string().optional(),
  draft: z.boolean().default(false),
});

const posts = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/posts" }),
  schema: articleText.extend({
    date: z.coerce.date(),
    lang: z.enum(["en", "ko"]).default("en"),
    tags: z.array(z.string()).default([]),
    categories: z.array(z.string()).default([]),
  }),
});

const translationFiles = glob({ pattern: "**/*.md", base: "./src/content/post-translations" });

const postTranslations = defineCollection({
  loader: {
    ...translationFiles,
    async load(context) {
      const root = fileURLToPath(context.config.root);
      // Astro's glob loader returns before pruning the cache when there are no matches.
      for (const { id, filePath } of context.store.values()) {
        if (filePath && !existsSync(resolve(root, filePath))) {
          context.store.delete(id);
        }
      }
      await translationFiles.load(context);
    },
  },
  schema: articleText,
});

export const collections = { posts, postTranslations };
