import { auth } from '@/lib/auth/server';
import { redirect } from 'next/navigation';

export const dynamic = 'force-dynamic';

export default async function RootPage() {
  const { data: session } = await auth.getSession();

  if (session?.user) {
    redirect('/dashboard');
  }

  redirect('/sign-in');
}