import { PageHeader } from "@/components/ui/page-header";
import { MetricCard } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Key, Shield, ClipboardList, FileClock } from "lucide-react";

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Dashboard"
        description="Overview of your QX Vault security posture and activity."
      />

      {/* Statistics Section */}
      <div className="grid gap-4 md:grid-cols-4">
        <MetricCard
          title="Secrets"
          value="24"
          description="12 protected"
        />
        <MetricCard
          title="Policies"
          value="8"
          description="All active"
        />
        <MetricCard
          title="Security Score"
          value="98%"
          description="Excellent"
        />
        <MetricCard
          title="Recent Events"
          value="12"
          description="Last 24 hours"
        />
      </div>

      {/* Quick Actions Section */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-lg font-semibold text-foreground">
            Quick Actions
          </CardTitle>
        </CardHeader>
        <CardContent className="pb-4">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Link href="/secrets">
              <Button asChild variant="outline" size="default" leftIcon={<Key className="h-4 w-4" />}>
                Create Secret
              </Button>
            </Link>
            <Link href="/secrets">
              <Button asChild variant="outline" size="default" leftIcon={<Shield className="h-4 w-4" />}>
                View Secrets
              </Button>
            </Link>
            <Link href="/policies">
              <Button asChild variant="outline" size="default" leftIcon={<ClipboardList className="h-4 w-4" />}>
                Create Policy
              </Button>
            </Link>
            <Link href="/audit-logs">
              <Button asChild variant="outline" size="default" leftIcon={<FileClock className="h-4 w-4" />}>
                Audit Logs
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>

      {/* Lower Dashboard */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Left Column: Security Status and Recent Activity */}
        <div className="flex flex-col gap-6">
          {/* Security Status Card */}
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-lg font-semibold text-foreground">
                Security Status
              </CardTitle>
            </CardHeader>
            <CardContent className="pb-4">
              <div className="flex items-start justify-between">
                <div>
                  <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                    ●
                  </span>
                  <span className="font-medium text-foreground">Status: Operational</span>
                </div>
                <Badge variant="success">Protected</Badge>
              </div>
              <p className="mt-2 text-sm text-muted-foreground">
                QX Vault security controls are operating normally.
              </p>
            </CardContent>
          </Card>

          {/* Recent Activity Card */}
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-lg font-semibold text-foreground">
                Recent Activity
              </CardTitle>
            </CardHeader>
            <CardContent className="pb-4 space-y-3 text-sm text-muted-foreground">
              <div className="flex items-start gap-2">
                <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                  •
                </span>
                <span>Secret created</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                  •
                </span>
                <span>Policy updated</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                  •
                </span>
                <span>API key rotated</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                  •
                </span>
                <span>Vault accessed</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                  •
                </span>
                <span>Security policy evaluated</span>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* ACE Status Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-semibold text-foreground">
              Adaptive Cryptography Engine
            </CardTitle>
          </CardHeader>
          <CardContent className="pb-4 space-y-2">
            <div className="flex items-start gap-2">
              <span className="flex h-3 w-3 items-center justify-center bg-primary/10 text-primary rounded-full">
                ●
              </span>
              <span className="font-medium text-foreground">Status: Operational</span>
            </div>
            <p className="text-sm text-muted-foreground">
              ACE is ready to evaluate security context and select an appropriate cryptographic strategy.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}