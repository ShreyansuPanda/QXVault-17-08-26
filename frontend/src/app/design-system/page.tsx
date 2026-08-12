"use client"

import * as React from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle, CardDescription, MetricCard, InformationCard, StatusCard, SectionCard, GlassCard } from "@/components/ui/card"
import { Badge, RiskBadge, CryptoBadge, StatusBadge, ClassificationBadge } from "@/components/ui/badge"
import { Input, SearchInput, PasswordInput, SecretInput, TextArea } from "@/components/ui/input"
import { DataTable } from "@/components/ui/data-table"
import { Alert } from "@/components/ui/alert"
import { Spinner, LoadingOverlay, Skeleton, Progress } from "@/components/ui/feedback"
import { Dialog, DialogTrigger, DialogContent, DialogHeader, DialogTitle, DialogDescription, AlertDialog, ConfirmationDialog } from "@/components/ui/dialog"
import { Drawer, DrawerTrigger, DrawerContent, DrawerHeader, DrawerTitle } from "@/components/ui/drawer"
import { Sheet, SheetTrigger, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { PageHeader } from "@/components/ui/page-header"
import { SidebarItem, NavigationGroup } from "@/components/ui/sidebar"
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs"
import { UserAvatar, UserChip, UserMenu } from "@/components/ui/avatar"
import { AlertTriangle, Lock, Key, Shield, Search, ChevronRight, User, Settings, LogOut, Monitor } from "lucide-react"

const sampleData = [
  { id: "1", name: "API Key - Production", type: "api_key", risk: "critical" as const, crypto: "HYBRID_AES_MLKEM", status: "active" as const, created: "2024-01-15" },
  { id: "2", name: "Database Password", type: "password", risk: "high" as const, crypto: "HIGH_SECURITY_AES", status: "active" as const, created: "2024-01-10" },
  { id: "3", name: "OAuth Token - GitHub", type: "token", risk: "medium" as const, crypto: "STANDARD_AES", status: "pending" as const, created: "2024-01-08" },
  { id: "4", name: "SSL Certificate", type: "certificate", risk: "low" as const, crypto: "PQC_READY", status: "active" as const, created: "2024-01-05" },
  { id: "5", name: "SSH Private Key", type: "private_key", risk: "critical" as const, crypto: "HYBRID_AES_MLKEM", status: "archived" as const, created: "2023-12-20" },
]

const columns = [
  { key: "name", header: "Name", sortable: true },
  { key: "type", header: "Type", render: (row: typeof sampleData[0]) => <ClassificationBadge classification={row.type} /> },
  { key: "risk", header: "Risk", render: (row: typeof sampleData[0]) => <RiskBadge level={row.risk} /> },
  { key: "crypto", header: "Crypto", render: (row: typeof sampleData[0]) => <CryptoBadge profile={row.crypto} /> },
  { key: "status", header: "Status", render: (row: typeof sampleData[0]) => <StatusBadge status={row.status} /> },
  { key: "created", header: "Created", sortable: true },
]

export default function DesignSystemPage() {
    const [alertDialogOpen, setAlertDialogOpen] = React.useState(false)
    const [confirmDialogOpen, setConfirmDialogOpen] = React.useState(false)
    const [loading, setLoading] = React.useState(false)
    const [progress, setProgress] = React.useState(0)

  React.useEffect(() => {
    const interval = setInterval(() => {
      setProgress((p) => (p >= 100 ? 0 : p + 10))
    }, 500)
    return () => clearInterval(interval)
   }, [setProgress])

  return (
    <div className="container mx-auto py-8 px-4">
      <PageHeader
        title="Design System"
        description="Complete component library for QX Vault"
        breadcrumb={<Breadcrumb items={[{ label: "Design System", current: true }]} />}
      />

      <Tabs defaultValue="buttons" className="mt-8 w-full">
        <TabsList className="w-full grid grid-cols-8">
          <TabsTrigger value="buttons">Buttons</TabsTrigger>
          <TabsTrigger value="cards">Cards</TabsTrigger>
          <TabsTrigger value="badges">Badges</TabsTrigger>
          <TabsTrigger value="inputs">Inputs</TabsTrigger>
          <TabsTrigger value="data">Data Table</TabsTrigger>
          <TabsTrigger value="feedback">Feedback</TabsTrigger>
          <TabsTrigger value="dialogs">Dialogs</TabsTrigger>
          <TabsTrigger value="navigation">Navigation</TabsTrigger>
        </TabsList>

        <TabsContent value="buttons" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Variants</h3>
            <div className="flex flex-wrap gap-4">
              <Button variant="default">Default</Button>
              <Button variant="secondary">Secondary</Button>
              <Button variant="destructive">Destructive</Button>
              <Button variant="outline">Outline</Button>
              <Button variant="ghost">Ghost</Button>
              <Button variant="link">Link</Button>
              <Button variant="success">Success</Button>
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Sizes</h3>
            <div className="flex items-center gap-4">
              <Button size="sm">Small</Button>
              <Button size="default">Default</Button>
              <Button size="lg">Large</Button>
              <Button size="xl">XLarge</Button>
              <Button size="icon"><Search className="h-4 w-4" /></Button>
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">With Icons</h3>
            <div className="flex flex-wrap gap-4">
              <Button leftIcon={<Lock className="h-4 w-4" />}>Lock</Button>
              <Button rightIcon={<ChevronRight className="h-4 w-4" />}>Next</Button>
              <Button variant="outline" leftIcon={<Search className="h-4 w-4" />}>Search</Button>
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">States</h3>
            <div className="flex flex-wrap gap-4">
              <Button loading>Loading</Button>
              <Button disabled>Disabled</Button>
              <Button variant="destructive" loading>Deleting...</Button>
            </div>
          </section>
        </TabsContent>

        <TabsContent value="cards" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Base Cards</h3>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              <Card>
                <CardHeader>
                  <CardTitle>Default Card</CardTitle>
                  <CardDescription>Basic card with header and content</CardDescription>
                </CardHeader>
                <CardContent>Card content goes here</CardContent>
              </Card>
              <SectionCard title="Section Card" description="With description and action">
                <Button size="sm" variant="ghost">View All</Button>
              </SectionCard>
              <InformationCard title="Info Card" description="Information card with action">
                <p>Content here</p>
              </InformationCard>
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Metric Cards</h3>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              <MetricCard title="Total Secrets" value="1,234" trend={{ value: 12, label: "vs last month", direction: "up" }} icon={<Key className="h-5 w-5" />} iconColor="primary" />
              <MetricCard title="Active Alerts" value="23" trend={{ value: 5, label: "vs last week", direction: "down" }} icon={<AlertTriangle className="h-5 w-5" />} iconColor="destructive" />
              <MetricCard title="Encryption Rate" value="99.9%" trend={{ value: 0.1, label: "vs yesterday", direction: "up" }} icon={<Shield className="h-5 w-5" />} iconColor="success" />
              <MetricCard title="Avg Response" value="42ms" trend={{ value: 2, label: "vs last hour", direction: "neutral" }} icon={<Monitor className="h-5 w-5" />} iconColor="info" />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Status & Glass Cards</h3>
            <div className="grid gap-4 md:grid-cols-3">
              <StatusCard title="Database" status="healthy" value="Connected" description="Primary cluster healthy" />
              <StatusCard title="API Gateway" status="warning" value="High Latency" description="P99 > 500ms" />
              <StatusCard title="Cache Layer" status="critical" value="Down" description="Redis cluster unreachable" />
              <GlassCard className="p-6" blur="lg">
                <h4 className="font-semibold">Glass Card</h4>
                <p className="text-sm text-muted-foreground mt-1">With backdrop blur effect</p>
              </GlassCard>
            </div>
          </section>
        </TabsContent>

        <TabsContent value="badges" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Base Badge Variants</h3>
            <div className="flex flex-wrap gap-3">
              <Badge variant="default">Default</Badge>
              <Badge variant="secondary">Secondary</Badge>
              <Badge variant="destructive">Destructive</Badge>
              <Badge variant="outline">Outline</Badge>
              <Badge variant="success">Success</Badge>
              <Badge variant="warning">Warning</Badge>
              <Badge variant="info">Info</Badge>
              <Badge variant="ghost">Ghost</Badge>
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Risk Badges</h3>
            <div className="flex flex-wrap gap-3">
              <RiskBadge level="critical" />
              <RiskBadge level="high" />
              <RiskBadge level="medium" />
              <RiskBadge level="low" />
              <RiskBadge level="info" />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Crypto Badges</h3>
            <div className="flex flex-wrap gap-3">
              <CryptoBadge profile="STANDARD_AES" />
              <CryptoBadge profile="HIGH_SECURITY_AES" />
              <CryptoBadge profile="HYBRID_AES_MLKEM" />
              <CryptoBadge profile="PQC_READY" />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Status & Classification Badges</h3>
            <div className="grid gap-4 md:grid-cols-2">
              <div>
                <h4 className="font-medium mb-2">Status Badges</h4>
                <div className="flex flex-wrap gap-3">
                  <StatusBadge status="active" />
                  <StatusBadge status="inactive" />
                  <StatusBadge status="pending" />
                  <StatusBadge status="archived" />
                  <StatusBadge status="draft" />
                  <StatusBadge status="published" />
                </div>
              </div>
              <div>
                <h4 className="font-medium mb-2">Classification Badges</h4>
                <div className="flex flex-wrap gap-3">
                  <ClassificationBadge classification="api_key" />
                  <ClassificationBadge classification="token" />
                  <ClassificationBadge classification="password" />
                  <ClassificationBadge classification="certificate" />
                  <ClassificationBadge classification="private_key" />
                  <ClassificationBadge classification="generic" />
                </div>
              </div>
            </div>
          </section>
        </TabsContent>

        <TabsContent value="inputs" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Input Variants</h3>
            <div className="grid gap-4 md:grid-cols-2 max-w-2xl">
              <Input label="Email" placeholder="user@example.com" type="email" />
              <Input label="Password" type="password" placeholder="••••••••" />
              <Input label="With Error" error="This field is required" />
              <Input label="With Helper" helperText="Enter your username" />
              <Input label="Disabled" disabled placeholder="Cannot edit" />
              <Input label="With Icon" leftIcon={<Search className="h-4 w-4" />} placeholder="Search..." />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Specialized Inputs</h3>
            <div className="grid gap-4 md:grid-cols-2 max-w-2xl">
              <SearchInput placeholder="Search secrets..." />
              <PasswordInput label="Password" placeholder="Enter password" showStrength strength={75} />
              <SecretInput label="API Key" placeholder="sk-..." revealable />
              <TextArea label="Description" placeholder="Enter description..." rows={3} />
            </div>
          </section>
        </TabsContent>

        <TabsContent value="data" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Data Table with Sorting, Filtering, Pagination</h3>
            <DataTable
              columns={columns}
              data={sampleData}
              keyExtractor={(row) => row.id}
              loading={false}
              showPagination={true}
            />
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Loading & Empty States</h3>
            <div className="grid gap-4 md:grid-cols-2">
              <DataTable columns={columns} data={[]} keyExtractor={(row) => row.id} loading />
              <DataTable columns={columns} data={[]} keyExtractor={(row) => row.id} emptyMessage="No secrets found" />
            </div>
          </section>
        </TabsContent>

        <TabsContent value="feedback" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Alerts</h3>
            <div className="grid gap-4 md:grid-cols-2">
              <Alert variant="default" title="Information" description="This is an informational alert" />
              <Alert variant="success" title="Success" description="Operation completed successfully" />
              <Alert variant="warning" title="Warning" description="Please review the configuration" />
              <Alert variant="destructive" title="Error" description="Something went wrong" />
              <Alert variant="info" title="Info" description="New feature available" />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Spinners & Skeletons</h3>
            <div className="flex items-center gap-4">
              <Spinner size="sm" />
              <Spinner size="md" />
              <Spinner size="lg" />
              <Spinner size="xl" />
            </div>
            <div className="mt-4 space-y-3">
              <Skeleton variant="text" width="200" />
              <Skeleton variant="text" width="300" />
              <Skeleton variant="circular" width={40} height={40} />
              <Skeleton variant="rectangular" width={200} height={100} />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Progress Bars</h3>
            <div className="space-y-4 max-w-md">
              <Progress value={progress} max={100} showLabel label="Upload Progress" />
              <Progress value={25} max={100} variant="success" label="Completed" />
              <Progress value={75} max={100} variant="warning" label="In Progress" />
              <Progress value={100} max={100} variant="destructive" label="Failed" />
              <Progress value={progress} max={100} size="sm" showLabel />
              <Progress value={progress} max={100} size="lg" showLabel />
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Loading Overlay</h3>
            <LoadingOverlay isLoading={loading} message="Processing...">
              <Card className="h-64">
                <CardContent className="flex h-full items-center justify-center">
                  <p className="text-muted-foreground">Content underneath loading overlay</p>
                </CardContent>
              </Card>
            </LoadingOverlay>
            <Button onClick={() => setLoading(!loading)}>{loading ? "Hide" : "Show"} Loading</Button>
          </section>
        </TabsContent>

        <TabsContent value="dialogs" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Modal Dialog</h3>
            <Dialog>
              <DialogTrigger asChild>
                <Button>Open Modal</Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Modal Title</DialogTitle>
                  <DialogDescription>This is a modal dialog with content</DialogDescription>
                </DialogHeader>
                <div className="py-4">Modal content goes here...</div>
              </DialogContent>
            </Dialog>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Alert Dialog</h3>
            <AlertDialog
              open={alertDialogOpen}
              onOpenChange={setAlertDialogOpen}
              title="Delete Secret"
              description="Are you sure you want to delete this secret? This action cannot be undone."
              onConfirm={() => console.log("Confirmed")}
              variant="destructive"
            />
            <Button variant="destructive" onClick={() => setAlertDialogOpen(true)}>Open Alert Dialog</Button>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Confirmation Dialog</h3>
            <ConfirmationDialog
              open={confirmDialogOpen}
              onOpenChange={setConfirmDialogOpen}
              title="Confirm Action"
              description="This will rotate the encryption key for all secrets."
              confirmText="Rotate Keys"
              onConfirm={() => console.log("Keys rotated")}
              variant="default"
            />
            <Button onClick={() => setConfirmDialogOpen(true)}>Open Confirmation</Button>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Drawer</h3>
            <Drawer>
              <DrawerTrigger asChild>
                <Button>Open Drawer (Right)</Button>
              </DrawerTrigger>
              <DrawerContent side="right">
                <DrawerHeader>
                  <DrawerTitle>Drawer Title</DrawerTitle>
                </DrawerHeader>
                <div className="py-4">Drawer content from the right...</div>
              </DrawerContent>
            </Drawer>
            <Drawer>
              <DrawerTrigger asChild>
                <Button variant="outline">Open Drawer (Left)</Button>
              </DrawerTrigger>
              <DrawerContent side="left">
                <DrawerHeader>
                  <DrawerTitle>Left Drawer</DrawerTitle>
                </DrawerHeader>
                <div className="py-4">Content from the left...</div>
              </DrawerContent>
            </Drawer>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Sheet</h3>
            <Sheet>
              <SheetTrigger asChild>
                <Button>Open Sheet</Button>
              </SheetTrigger>
              <SheetContent side="bottom">
                <SheetHeader>
                  <SheetTitle>Bottom Sheet</SheetTitle>
                </SheetHeader>
                <div className="py-4">Sheet content from bottom...</div>
              </SheetContent>
            </Sheet>
          </section>
        </TabsContent>

        <TabsContent value="navigation" className="space-y-8">
          <section>
            <h3 className="text-lg font-semibold mb-4">Breadcrumb</h3>
            <Breadcrumb items={[
              { label: "Home", href: "/" },
              { label: "Vault", href: "/vault" },
              { label: "Secrets", href: "/vault/secrets" },
              { label: "API Key", current: true },
            ]} />
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Sidebar Navigation</h3>
            <div className="w-64 border rounded-lg p-4">
              <NavigationGroup label="Vault">
                <SidebarItem label="Dashboard" href="/dashboard" icon={<Monitor className="h-4 w-4" />} active />
                <SidebarItem label="Secrets" href="/secrets" icon={<Key className="h-4 w-4" />} badge={5} badgeVariant="destructive" />
                <SidebarItem label="Policies" href="/policies" icon={<Shield className="h-4 w-4" />} />
              </NavigationGroup>
              <NavigationGroup label="Settings">
                <SidebarItem label="General" href="/settings" icon={<Settings className="h-4 w-4" />} />
                <SidebarItem label="Security" href="/settings/security" icon={<Lock className="h-4 w-4" />} />
              </NavigationGroup>
            </div>
          </section>
          <section>
            <h3 className="text-lg font-semibold mb-4">Tabs</h3>
            <Tabs defaultValue="tab1">
              <TabsList>
                <TabsTrigger value="tab1">Tab One</TabsTrigger>
                <TabsTrigger value="tab2">Tab Two</TabsTrigger>
                <TabsTrigger value="tab3">Tab Three</TabsTrigger>
              </TabsList>
              <TabsContent value="tab1">
                <div className="py-4">Content for Tab One</div>
              </TabsContent>
              <TabsContent value="tab2">
                <div className="py-4">Content for Tab Two</div>
              </TabsContent>
              <TabsContent value="tab3">
                <div className="py-4">Content for Tab Three</div>
              </TabsContent>
            </Tabs>
          </section>
        </TabsContent>
      </Tabs>

      <section className="mt-16">
        <h2 className="text-xl font-semibold mb-4">Avatar Components</h2>
        <div className="flex flex-wrap items-center gap-6">
          <div className="flex items-center gap-4">
            <UserAvatar size="sm" alt="User" fallback="U" />
            <UserAvatar size="md" alt="User" fallback="U" />
            <UserAvatar size="lg" alt="User" fallback="U" />
            <UserAvatar size="xl" alt="User" fallback="U" />
            <UserAvatar size="2xl" alt="User" fallback="U" />
          </div>
          <div className="flex flex-col gap-4">
            <UserChip name="John Doe" email="john@example.com" showEmail />
            <UserChip name="Jane Smith" email="jane@company.com" avatar="https://api.dicebear.com/7.x/avataaars/svg?seed=Jane" showEmail size="lg" />
          </div>
          <UserMenu
            user={{ name: "John Doe", email: "john@example.com" }}
            items={[
              { label: "Profile", icon: <User className="h-4 w-4" />, onClick: () => {} },
              { label: "Settings", icon: <Settings className="h-4 w-4" />, onClick: () => {} },
              { label: "Sign Out", icon: <LogOut className="h-4 w-4" />, onClick: () => {}, variant: "destructive" },
            ]}
          />
        </div>
      </section>
    </div>
  )
}