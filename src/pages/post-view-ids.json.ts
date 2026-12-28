import { getCollection } from "astro:content";

export async function GET() {
  const posts = await getCollection("posts", ({ data }) => !data.draft);
  return Response.json(posts.map(({ id }) => id));
}
