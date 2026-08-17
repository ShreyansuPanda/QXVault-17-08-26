import * as React from "react";
import { AppShell } from "@/components/layout/app-shell";
import { SidebarProvider } from "@/components/navigation/sidebar-context";
import type { ReactNode } from "react";
import { auth } from "@/lib/auth/server";
import { redirect } from "next/navigation";

export const metadata = {
  title: "QX Vault - Application",
};

// Server action for signing out
async function signOutAction() {
  "use server";
  await auth.signOut();
  redirect('/sign-in');
}

export default async function AppLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  const { data: session } = await auth.getSession();

  return (
    <SidebarProvider>
      <div className="flex justify-between items-center p-4 bg-gray-800">
        {session?.user ? (
          <>
            <span className="text-white">Signed in as {session.user.name}</span>
            <form action={signOutAction} className="flex">
              <button type="submit" className="text-sm text-indigo-400 hover:underline">
                Sign out
              </button>
            </form>
          </>
        ) : (
          <>
            <a href="/sign-in" className="text-sm text-indigo-400 hover:underline">
              Sign in
            </a>
            <a href="/sign-up" className="ml-4 text-sm text-indigo-400 hover:underline">
              Sign up
            </a>
          </>
        )}
      </div>
      <AppShell>{children}</AppShell>
    </SidebarProvider>
  );
}