"use client";

import * as React from "react";
import { PageHeader } from "@/components/ui/page-header";
import { MetricCard } from "@/components/ui/card";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { SearchInput } from "@/components/ui/input";
import { DataTable, Column } from "@/components/ui/data-table";
import { 
   Eye,
   Pencil,
   RefreshCw,
   Trash2,
   Plus
} from "lucide-react";

// Dialog imports
import { 
   Dialog, 
   DialogContent, 
   DialogHeader, 
   DialogFooter, 
   DialogTitle, 
   DialogDescription,
   ConfirmationDialog
} from "@/components/ui/dialog";
type BackendSecretMetadata = {
  additional?: {
    secret_type?: string;
  };
};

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

type BackendResponseSingle = {
  success: boolean;
  message: string;
  data: BackendSecret;
};

type VaultItem = {
  id: string;
  name: string;
  type: string;
  environment: string;
  status: "Protected" | "Warning" | "Inactive";
  lastAccessed: string;
  updated: string;
};

export default function VaultPage() {
  const [searchTerm, setSearchTerm] = React.useState("");
  const [statusFilter, setStatusFilter] = React.useState("All");
  const [typeFilter, setTypeFilter] = React.useState("All");
   const [vaultItems, setVaultItems] = React.useState<VaultItem[]>([]);
   const [viewDialogOpen, setViewDialogOpen] = React.useState(false);
   const [editDialogOpen, setEditDialogOpen] = React.useState(false);
   const [deleteDialogOpen, setDeleteDialogOpen] = React.useState(false);
   const [selectedSecretId, setSelectedSecretId] = React.useState<string | null>(null);
   const [editName, setEditName] = React.useState('');
   const [viewSecret, setViewSecret] = React.useState<BackendSecret | null>(null);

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

  // Fetch vault items from API and map to UI format
  const fetchVaultItems = React.useCallback(async (): Promise<VaultItem[]> => {
    try {
      const response = await fetch('/api/v1/vault/secrets');
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data: BackendResponse = await response.json();
      // Map backend secrets to frontend VaultItem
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
      console.error('Failed to fetch vault items:', error);
      throw error; // Re-throw so the caller can handle it
    }
   }, []); // Empty dependencies because the function doesn't depend on any props or state

    // Fetch a single secret by ID
    const fetchSecretById = React.useCallback(async (secretId: string): Promise<BackendSecret> => {
      try {
        const response = await fetch(`/api/v1/vault/secrets/${secretId}`);
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data: BackendResponseSingle = await response.json();
        // The backend returns { success: true, message: string, data: SecretResponse }
        if (!data.success || !data.data) {
          throw new Error('Secret not found or invalid response');
        }
        return data.data;
      } catch (error) {
        console.error('Failed to fetch secret by ID:', error);
        throw error;
      }
    }, []); // Empty dependencies

// Update a secret
    const updateSecret = React.useCallback(async (secretId: string, name: string, value: string): Promise<void> => {
      try {
        const response = await fetch(`/api/v1/vault/secrets/${secretId}`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ name, value }),
        });
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
      } catch (error) {
        console.error('Failed to update secret:', error);
        throw error;
      }
    }, []);

   // Delete a secret
   const deleteSecret = React.useCallback(async (secretId: string): Promise<void> => {
     try {
       const response = await fetch(`/api/v1/vault/secrets/${secretId}`, {
         method: 'DELETE',
       });
       if (!response.ok) {
         throw new Error(`HTTP error! status: ${response.status}`);
       }
     } catch (error) {
       console.error('Failed to delete secret:', error);
       throw error;
     }
}, []); 

// Fetch vault items on mount and set state
  React.useEffect(() => {
    (async () => {
      try {
        const itemsData = await fetchVaultItems();
        setVaultItems(itemsData);
      } catch (error) {
        console.error('Failed to fetch vault items in effect:', error);
        setVaultItems([]);
      }
    })();
  }, [fetchVaultItems]);


// Fetch secret for view dialog when it opens
  React.useEffect(() => {
    if (viewDialogOpen && selectedSecretId) {
      fetchSecretById(selectedSecretId)
        .then(secret => {
          setViewSecret(secret);
        })
        .catch(err => {
          console.error('Failed to fetch secret for view:', err);
          setViewSecret(null);
        });
    } else {
      // Clear view secret when dialog closes
      setViewSecret(null);
    }
  }, [viewDialogOpen, selectedSecretId, fetchSecretById]);



    const handleViewClick = (secretId: string) => {
      setSelectedSecretId(secretId);
      setViewDialogOpen(true);
    };

const handleEditClick = (secretId: string) => {
    setSelectedSecretId(secretId);
    // Try to get the secret from vaultItems
    const secret = vaultItems.find(item => item.id === secretId);
    if (secret) {
      setEditName(secret.name);
    } else {
      // Fetch the secret
      fetchSecretById(secretId)
        .then(secret => {
          setEditName(secret.name);
        })
        .catch(err => {
          console.error('Failed to fetch secret for edit:', err);
          setEditName('');
        });
    }
  setEditDialogOpen(true);
  };

const handleDeleteClick = (secretId: string) => {
    setSelectedSecretId(secretId);
    setDeleteDialogOpen(true);
  };

  // Filter the vault data based on search term and filters
  const filteredItems = React.useMemo(() => {
    return vaultItems.filter((item) => {
      const matchesSearch = 
        item.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        item.type.toLowerCase().includes(searchTerm.toLowerCase()) ||
        item.environment.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesStatus = 
        statusFilter === "All" || item.status === statusFilter;

      const matchesType = 
        typeFilter === "All" || item.type === typeFilter;

      return matchesSearch && matchesStatus && matchesType;
    });
  }, [searchTerm, statusFilter, typeFilter, vaultItems]);

  // Define the columns for the DataTable
  const columns: Column<VaultItem>[] = [
    {
      key: "name",
      header: "Name",
      sortable: true,
    },
    {
      key: "type",
      header: "Type",
      sortable: true,
    },
    {
      key: "environment",
      header: "Environment",
      sortable: true,
    },
    {
      key: "status",
      header: "Status",
      sortable: true,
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
      sortable: true,
    },
    {
      key: "updated",
      header: "Updated",
      sortable: true,
    },
       {
         key: "actions",
         header: "Actions",
         sortable: false,
         render: (item) => (
           <div className="flex gap-2">
             <Button variant="outline" size="icon" aria-label="View" onClick={() => handleViewClick(item.id)}>
               <Eye className="h-4 w-4" />
             </Button>
             <Button variant="outline" size="icon" aria-label="Edit" onClick={() => handleEditClick(item.id)}>
               <Pencil className="h-4 w-4" />
             </Button>
             <Button variant="outline" size="icon" aria-label="Rotate">
               <RefreshCw className="h-4 w-4" />
             </Button>
             <Button variant="destructive" size="icon" aria-label="Delete" onClick={() => handleDeleteClick(item.id)}>
               <Trash2 className="h-4 w-4" />
             </Button>
           </div>
         ),
       },
  ];

  // Clear filters function
  const clearFilters = () => {
    setSearchTerm("");
    setStatusFilter("All");
    setTypeFilter("All");
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Vault"
        description="Secure credential and secret management."
        action={
          <a href="/secrets">
            <Button asChild variant="default" size="default" leftIcon={<Plus className="h-4 w-4" />}>
              Create Secret
            </Button>
          </a>
        }
      />

       {/* Vault Security Summary */}
       <div className="grid gap-4 md:grid-cols-4">
         <MetricCard
           title="Total Secrets"
           value={vaultItems.length}
           description="All secrets"
         />
         <MetricCard
           title="Protected"
           value={vaultItems.filter((item) => item.status === "Protected").length}
           description="Securely stored"
         />
         <MetricCard
           title="Recently Accessed"
           value={vaultItems.filter((item) => item.lastAccessed === "Recently accessed").length}
           description="Last 24 hours"
         />
         <MetricCard
           title="Security Status"
           value="Protected"
           description="All systems operational"
         />
       </div>

      {/* Search and Filter Toolbar */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-lg font-semibold text-foreground">
            Filter Secrets
          </CardTitle>
        </CardHeader>
        <CardContent className="pb-4">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <SearchInput
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search secrets..."
              onClear={() => setSearchTerm("")}
            />
            <div>
              <label htmlFor="status-filter" className="mb-1.5 block text-sm font-medium text-foreground">
                Status
              </label>
              <select
                id="status-filter"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="All">All Statuses</option>
                <option value="Protected">Protected</option>
                <option value="Warning">Warning</option>
                <option value="Inactive">Inactive</option>
              </select>
            </div>
            <div>
              <label htmlFor="type-filter" className="mb-1.5 block text-sm font-medium text-foreground">
                Type
              </label>
              <select
                id="type-filter"
                value={typeFilter}
                onChange={(e) => setTypeFilter(e.target.value)}
                className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="All">All Types</option>
                <option value="API Key">API Key</option>
                <option value="Token">Token</option>
                <option value="Credential">Credential</option>
                <option value="Secret">Secret</option>
                <option value="Certificate">Certificate</option>
              </select>
            </div>
            <div className="flex items-end">
              <Button onClick={clearFilters} variant="outline" size="default">
                Clear Filters
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Vault Table */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-lg font-semibold text-foreground">
            Vault Secrets
          </CardTitle>
        </CardHeader>
        <CardContent>
          {filteredItems.length > 0 ? (
            <DataTable
              columns={columns}
              data={filteredItems}
              keyExtractor={(item) => item.id}
              showPagination={true}
              pageSize={5}
              pageSizeOptions={[5, 10, 20]}
            />
          ) : (
            <div className="text-center py-8">
              <p className="text-muted-foreground">No secrets found</p>
              <p className="text-sm text-muted-foreground">
                Try adjusting your search or filters.
              </p>
            </div>
          )}
        </CardContent>
       </Card>

       {/* View Dialog */}
        <Dialog open={viewDialogOpen} onOpenChange={(open) => {
          if (!open) {
            setViewSecret(null);
          }
          setViewDialogOpen(open);
        }}>
         <DialogContent className="max-w-md">
           <DialogHeader>
             <DialogTitle>View Secret</DialogTitle>
              <DialogDescription>
                {(viewSecret
                  ? (
                    <>
                      <span><strong>ID:</strong> {viewSecret.secret_id}</span><br/>
                      <span><strong>Name:</strong> {viewSecret.name}</span><br/>
                      <span><strong>Algorithm:</strong> {viewSecret.algorithm}</span><br/>
                      <span><strong>Created At:</strong> {new Date(viewSecret.created_at).toLocaleString()}</span><br/>
                      <span><strong>Updated At:</strong> {new Date(viewSecret.updated_at).toLocaleString()}</span><br/>
                      <span><strong>Type:</strong> {viewSecret.metadata.additional?.secret_type || 'N/A'}</span>
                    </>
                  )
                  : (
                    <span>Loading secret...</span>
                  ))}
              </DialogDescription>
           </DialogHeader>
           <DialogFooter>
             <Button onClick={() => setViewDialogOpen(false)} variant="outline">
               Close
             </Button>
           </DialogFooter>
         </DialogContent>
       </Dialog>

       {/* Edit Dialog */}
       <Dialog open={editDialogOpen} onOpenChange={(open) => setEditDialogOpen(open)}>
         <DialogContent className="max-w-md">
           <DialogHeader>
             <DialogTitle>Edit Secret</DialogTitle>
              <DialogDescription>
                Edit the secret&apos;s name.
              </DialogDescription>
           </DialogHeader>
           <DialogContent>
             <div className="space-y-4">
               <div>
                 <label htmlFor="edit-name" className="mb-2 block text-sm font-medium text-foreground">
                   Name
                 </label>
                 <input
                   id="edit-name"
                   value={editName}
                   onChange={(e) => setEditName(e.target.value)}
                   className="block w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                   required
                 />
               </div>
             </div>
           </DialogContent>
           <DialogFooter>
             <Button onClick={() => setEditDialogOpen(false)} variant="outline">
               Cancel
             </Button>
<Button
                onClick={async () => {
                  if (selectedSecretId) {
                    try {
                      // First, reveal the secret to get its current value
                      const response = await fetch(`/api/v1/vault/secrets/${selectedSecretId}/reveal`);
                      if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                      }
                      const data = await response.json();
                      if (!data.success || !data.data || !data.data.plaintext) {
                        throw new Error('Failed to reveal secret or invalid response');
                      }
                      const revealedValue = data.data.plaintext;
                      
                      // Now update the secret with the (possibly new) name and (same) value
                      await updateSecret(selectedSecretId, editName, revealedValue);
                      setEditDialogOpen(false);
                      // Refetch the vault items
                      const itemsData = await fetchVaultItems();
                      setVaultItems(itemsData);
                    } catch (err) {
                      console.error('Failed to update secret:', err);
                      // Optionally, show an error to the user
                    }
                  }
                }}
                variant="default"
              >
                Save
              </Button>
           </DialogFooter>
         </DialogContent>
       </Dialog>

       {/* Delete Confirmation Dialog */}
       <ConfirmationDialog
         open={deleteDialogOpen}
         onOpenChange={(open) => setDeleteDialogOpen(open)}
         title="Delete Secret"
         description="Are you sure you want to delete this secret? This action cannot be undone."
         confirmText="Delete"
         cancelText="Cancel"
         variant="destructive"
onConfirm={async () => {
            if (selectedSecretId) {
              try {
                await deleteSecret(selectedSecretId);
                setDeleteDialogOpen(false);
                // Refetch the vault items
                const itemsData = await fetchVaultItems();
                setVaultItems(itemsData);
              } catch (err) {
                console.error('Failed to delete secret:', err);
                setDeleteDialogOpen(false);
                // Optionally, show an error to the user
              }
            }
          }}
       />
     </div>
   );
}