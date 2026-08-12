export default function Home() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-background">
      <main className="flex flex-1 w-full max-w-3xl flex-col items-center justify-between py-32 px-16">
        <div className="flex flex-col items-center gap-6 text-center">
          <h1 className="text-4xl font-semibold leading-10 tracking-tight text-foreground">
            QX Vault
          </h1>
          <p className="max-w-md text-lg leading-8 text-muted-foreground">
            Adaptive Cryptography Engine — Secure Secret Management
          </p>
        </div>
      </main>
    </div>
  );
}