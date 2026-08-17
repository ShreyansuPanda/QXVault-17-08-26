"use client";

import * as React from "react";
import { PageHeader } from "@/components/ui/page-header";
import { MetricCard } from "@/components/ui/card";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { DataTable, Column } from "@/components/ui/data-table";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog";
import { Plus, Trash2 } from "lucide-react";

type SecretItem = {
  id: string;
  name: string;
  type: string;
  environment: string;
  status: "Protected" | "Warning" | "Inactive";
  lastAccessed: string;
  updated: string;
};

interface BackendSecretMetadata {
  additional?: {
    secret_type?: string;
  };
}

type BackendSecret = {
  secret_id: string;
  name: string;
  algorithm: string;
  created_at: string; // ISO string
  updated_at: string; // ISO string
  metadata: BackendSecretMetadata;
};

type BackendResponse = {
  success: boolean;
  message: string;
  data: {
    secrets: BackendSecret[];
  };
};

export default function SecretsPage() {
  const [secrets, setSecrets] = React.useState<SecretItem[]>([]);

  // Dialog state
  const [createSecretDialogOpen, setCreateSecretDialogOpen] = React.useState(false);
  // Form state
  const [createName, setCreateName] = React.useState("");
  const [createType, setCreateType] = React.useState("API Key");
  const [createEnvironment, setCreateEnvironment] = React.useState("Production");
  const [createValue, setCreateValue] = React.useState(""); // Secret value

  // Helper to format date to relative string
  const formatDate = (dateString: string): string => {
    const now = new Date();
    const updated = new Date(dateString);
    const diffTime = Math.abs(now.getTime() - updated.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) {
      return "Today";
    } else if (diffDays === 1) {
      return "Yesterday";
    } else if (diffDays < 7) {
      return `${diffDays} days ago`;
    } else if (diffDays < 14) {
      return "Last week";
    } else {
      const weeks = Math.ceil(diffDays / 7);
      return `${weeks} week${weeks > 1 ? "s" : ""} ago`;
    }
  };

  // Fetch secrets from API - returns the secrets array
  const fetchSecrets = React.useCallback(async (): Promise<SecretItem[]> => {
    try {
      const response = await fetch('/api/v1/vault/secrets');
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data: BackendResponse = await response.json();
      // Map backend secrets to frontend SecretItem
      return data.data.secrets.map((secret) => ({
        id: secret.secret_id,
        name: secret.name,
        type: secret.metadata.additional?.secret_type || "API Key",
        environment: "Production", // Not stored in backend, default to Production
        status: "Protected", // Not stored in backend, default to Protected
        lastAccessed: "Never", // Not stored in backend, default to Never
        updated: formatDate(secret.updated_at),
      }));
    } catch (error) {
      console.error('Failed to fetch secrets:', error);
      throw error; // Re-throw so the caller can handle it
    }
  }, []); // Empty dependencies because the function doesn't depend on any props or state

  // Fetch secrets on mount and set state
  React.useEffect(() => {
    (async () => {
      try {
        const secretsData = await fetchSecrets();
        setSecrets(secretsData);
      } catch (error) {
        console.error('Failed to fetch secrets in effect:', error);
        setSecrets([]);
      }
    })();
  }, [fetchSecrets]);

  // Handler to open create secret dialog
  const handleOpenCreateSecret = () => {
    setCreateSecretDialogOpen(true);
    // Reset form
    setCreateName("");
    setCreateType("API Key");
    setCreateEnvironment("Production");
    setCreateValue("");
  };

  // Handler to close create secret dialog
  const handleCloseCreateSecret = () => {
    setCreateSecretDialogOpen(false);
  };

  // Handler to submit create secret
  const handleSubmitCreateSecret = async () => {
    // Validate
    if (!createName || !createType || !createValue) {
      return;
    }

    try {
       // Map UI secret type to backend secret_type enum value
       const typeMap: Record<string, string> = {
         "API Key": "api_key",
         "Token": "token",
         "Credential": "password",
         "Secret": "other",
         "Certificate": "certificate",
       };
       const backendSecretType = typeMap[createType] ?? "api_key";

       const response = await fetch('/api/v1/vault/secrets', {
         method: 'POST',
         headers: {
           'Content-Type': 'application/json',
         },
          body: JSON.stringify({
            identifier: Math.random().toString(36).substr(2, 9), // Generate a random identifier
            name: createName,
            value: createValue,
            secret_type: backendSecretType,
            labels: { environment: createEnvironment },
          }),
       });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // After successful creation, refresh the secrets list
      const newSecrets = await fetchSecrets();
      setSecrets(newSecrets);
    } catch (error) {
      console.error('Failed to create secret:', error);
    } finally {
      // Close dialog and reset form
      handleCloseCreateSecret();
    }
  };

  // Handler to delete secret
  const handleDeleteSecret = async (id: string) => {
    try {
      const response = await fetch(`/api/v1/vault/secrets/${id}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // After successful deletion, refresh the secrets list
      const newSecrets = await fetchSecrets();
      setSecrets(newSecrets);
    } catch (error) {
      console.error('Failed to delete secret:', error);
    }
  };

  // Calculate metrics
  const totalSecrets = secrets.length;
  const protectedSecrets = secrets.filter((s) => s.status === "Protected").length;
  const recentlyAccessed = secrets.filter((s) => s.lastAccessed === "Recently accessed").length;
  const expiringSoon = 0; // We don't have expiry data in demo, so we'll set to 0

  // Define the columns for the DataTable
  const columns: Column<SecretItem>[] = [
    {
      key: "name",
      header: "Name",
    },
    {
      key: "type",
      header: "Type",
    },
    {
      key: "environment",
      header: "Environment",
    },
    {
      key: "status",
      header: "Status",
      render: (item) => {
        let variant: "default" | "secondary" | "success" | "warning" | "destructive" = "default";
        switch (item.status) {
          case "Protected":
            variant = "success";
            break;
          case "Warning":
            variant = "warning";
            break;
          case "Inactive":
            variant = "destructive";
            break;
          default:
            variant = "secondary";
        }
        return (
          <Badge variant={variant}>
            {item.status}
          </Badge>
        );
      },
    },
    {
      key: "lastAccessed",
      header: "Last Accessed",
    },
    {
      key: "updated",
      header: "Updated",
    },
    {
      key: "actions",
      header: "Actions",
      render: (item) => (
        <Button variant="outline" size="icon" aria-label="Delete secret" onClick={() => handleDeleteSecret(item.id)}>
          <Trash2 className="h-4 w-4" />
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Secrets"
        description="Manage and securely access your stored secrets."
        action={
          <Button variant="default" size="default" leftIcon={<Plus className="h-4 w-4" />} onClick={handleOpenCreateSecret}>
            Create Secret
          </Button>
        }
      />

      {/* Secrets Overview (Metrics) */}
      <div className="grid gap-4 md:grid-cols-4">
        <MetricCard title="Total Secrets" value={totalSecrets} description="All secrets" />
        <MetricCard title="Protected" value={protectedSecrets} description="Securely stored" />
        <MetricCard title="Recently Accessed" value={recentlyAccessed} description="Last 24 hours" />
        <MetricCard title="Expiring Soon" value={expiringSoon} description="Needing rotation" />
      </div>

      {/* Secrets Table */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-lg font-semibold text-foreground">
            Secrets
          </CardTitle>
        </CardHeader>
        <CardContent>
          <DataTable
            columns={columns}
            data={secrets}
            keyExtractor={(item) => item.id}
            showPagination={false}
          />
        </CardContent>
      </Card>

      {/* Create Secret Dialog */}
      <Dialog open={createSecretDialogOpen} onOpenChange={setCreateSecretDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Create Secret</DialogTitle>
            <DialogDescription>
              Enter the details for the new secret. The secret value will be stored securely.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <label htmlFor="create-secret-name" className="block text-sm font-medium text-foreground mb-2">
                Name
              </label>
              <input
                type="text"
                id="create-secret-name"
                value={createName}
                onChange={(e) => setCreateName(e.target.value)}
                className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                required
              />
            </div>
            <div>
              <label htmlFor="create-secret-type" className="block text-sm font-medium text-foreground mb-2">
                Type
              </label>
              <select
                id="create-secret-type"
                value={createType}
                onChange={(e) => setCreateType(e.target.value)}
                className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="API Key">API Key</option>
                <option value="Token">Token</option>
                <option value="Credential">Credential</option>
                <option value="Secret">Secret</option>
                <option value="Certificate">Certificate</option>
              </select>
            </div>
            <div>
              <label htmlFor="create-secret-environment" className="block text-sm font-medium text-foreground mb-2">
                Environment
              </label>
              <select
                id="create-secret-environment"
                value={createEnvironment}
                onChange={(e) => setCreateEnvironment(e.target.value)}
                className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="Production">Production</option>
                <option value="Staging">Staging</option>
                 <option value="Development">Development</option>
              </select>
            </div>
            <div>
              <label htmlFor="create-secret-value" className="block text-sm font-medium text-foreground mb-2">
                Secret Value
              </label>
              <input
                type="text"
                id="create-secret-value"
                value={createValue}
                onChange={(e) => setCreateValue(e.target.value)}
                className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                required
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" size="default" onClick={handleCloseCreateSecret}>
              Cancel
            </Button>
            <Button variant="default" size="default" onClick={handleSubmitCreateSecret}>
              Create Secret
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}