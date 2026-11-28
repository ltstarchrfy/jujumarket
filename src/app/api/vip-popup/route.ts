import { NextResponse } from "next/server";
import { readFileSync, existsSync } from "fs";
import { join } from "path";

export async function GET() {
  // Prefer the compressed .jpg (saves ~90% bandwidth); fall back to legacy .png
  const possiblePaths = [
    join(process.cwd(), "public", "vip-popup.jpg"),
    join(process.cwd(), "..", "..", "public", "vip-popup.jpg"),
    join(process.cwd(), "public", "vip-popup.png"),
    join(process.cwd(), "..", "..", "public", "vip-popup.png"),
    "/home/z/my-project/public/vip-popup.jpg",
    "/home/z/my-project/public/vip-popup.png",
  ];

  for (const imagePath of possiblePaths) {
    try {
      if (existsSync(imagePath)) {
        const imageBuffer = readFileSync(imagePath);
        const isPng = imagePath.endsWith(".png");
        return new NextResponse(imageBuffer, {
          headers: {
            "Content-Type": isPng ? "image/png" : "image/jpeg",
            // 7 days: popup image rarely changes; repeat visitors don't re-download
            "Cache-Control": "public, max-age=604800, stale-while-revalidate=86400",
          },
        });
      }
    } catch {
      // continue to next path
    }
  }

  return new NextResponse("Not Found", { status: 404 });
}
