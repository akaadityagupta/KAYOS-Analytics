import { auth, currentUser } from "@clerk/nextjs/server";
import { prisma } from "@/lib/prisma";

export async function getOrCreateUser() {
  const { userId } = await auth();
  if (!userId) throw new Error("Unauthorized");

  // ── upsert use karo — create ya update, duplicate error nahi aayega ──
  const clerkUser = await currentUser();

  const user = await prisma.user.upsert({
    where: { clerkId: userId },
    update: {
      email:    clerkUser?.emailAddresses?.[0]?.emailAddress ?? "",
      name:     `${clerkUser?.firstName ?? ""} ${clerkUser?.lastName ?? ""}`.trim() || null,
      imageUrl: clerkUser?.imageUrl ?? null,
    },
    create: {
      clerkId:  userId,
      email:    clerkUser?.emailAddresses?.[0]?.emailAddress ?? "",
      name:     `${clerkUser?.firstName ?? ""} ${clerkUser?.lastName ?? ""}`.trim() || null,
      imageUrl: clerkUser?.imageUrl ?? null,
    },
  });

  return user;
}