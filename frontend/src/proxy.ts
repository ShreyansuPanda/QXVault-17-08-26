import { auth } from '@/lib/auth/server';

export default auth.middleware({
  // Redirects unauthenticated users to sign-in page
  loginUrl: '/sign-in',
});

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     * - auth (auth routes)
     * - sign-in (sign-in page)
     * - sign-up (sign-up page)
     */
    '/((?!api|_next/static|_next/image|favicon.ico|auth|sign-in|sign-up).*)',
  ],
};