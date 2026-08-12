import * as React from "react"
import { cn } from "@/lib/utils"
import { Button } from "./button"
import { ChevronUp, ChevronDown } from "lucide-react"

export interface Column<T> {
  key: string
  header: string
  render?: (row: T, index: number) => React.ReactNode
  sortable?: boolean
  filterable?: boolean
  width?: string
  align?: "left" | "center" | "right"
  className?: string
}

export interface DataTableProps<T> {
  columns: Column<T>[]
  data: T[]
  keyExtractor: (row: T) => string
  loading?: boolean
  emptyMessage?: string
  onSort?: (key: string, direction: "asc" | "desc") => void
  onFilter?: (filters: Record<string, string>) => void
  onRowClick?: (row: T) => void
  className?: string
  showPagination?: boolean
  pageSize?: number
  pageSizeOptions?: number[]
}

function ColumnHeader<T>({
  column,
  sortConfig,
  onSort,
  onFilter,
  filterValue,
  onFilterChange,
}: {
  column: Column<T>
  sortConfig: { key: string; direction: "asc" | "desc" } | null
  onSort: (key: string) => void
  onFilter: (key: string, value: string) => void
  filterValue: string
  onFilterChange: (value: string) => void
}) {
  const isSorted = sortConfig?.key === column.key
  const direction = isSorted ? sortConfig.direction : null

  const handleClick = () => {
    if (column.sortable) onSort(column.key)
  }

  const handleFilterChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    onFilterChange(e.target.value)
    if (column.filterable) onFilter(column.key, e.target.value)
  }

  return (
    <th
      className={cn(
        "px-4 py-3 text-left text-xs font-semibold text-muted-foreground uppercase tracking-wider",
        column.sortable && "cursor-pointer select-none hover:bg-muted",
        column.align === "center" && "text-center",
        column.align === "right" && "text-right",
        column.className
      )}
      style={{ width: column.width }}
      onClick={handleClick}
    >
      <div className="flex items-center gap-1.5">
        <span>{column.header}</span>
        {column.sortable && (
          <span className="flex flex-col gap-0">
            {isSorted && direction === "asc" ? (
              <ChevronUp className="h-3 w-3 text-primary" />
            ) : (
              <ChevronUp className="h-3 w-3 text-muted-foreground/30" />
            )}
            {isSorted && direction === "desc" ? (
              <ChevronDown className="h-3 w-3 text-primary" />
            ) : (
              <ChevronDown className="h-3 w-3 text-muted-foreground/30" />
            )}
          </span>
        )}
        {column.filterable && (
          <input
            type="text"
            value={filterValue}
            onChange={handleFilterChange}
            placeholder="Filter..."
            className="ml-2 h-6 w-32 rounded border border-input bg-background px-2 py-0.5 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
          />
        )}
      </div>
    </th>
  )
}

function TableRow<T>({
  row,
  columns,
  index,
  onClick,
  selected,
}: {
  row: T
  columns: Column<T>[]
  index: number
  onClick?: (row: T) => void
  selected?: boolean
}) {
  return (
    <tr
      className={cn(
        "border-b border-border/50 transition-colors",
        onClick && "cursor-pointer hover:bg-muted/50",
        selected && "bg-primary/5",
        index % 2 === 1 && "bg-muted/30"
      )}
      onClick={() => onClick?.(row)}
    >
      {columns.map((column) => (
        <td
          key={column.key}
          className={cn(
            "px-4 py-3 text-sm",
            column.align === "center" && "text-center",
            column.align === "right" && "text-right",
            column.className
          )}
          style={{ width: column.width }}
        >
          {column.render ? column.render(row, index) : String((row as Record<string, unknown>)[column.key] ?? "")}
        </td>
      ))}
    </tr>
  )
}

function EmptyState({ message, colSpan }: { message: string; colSpan: number }) {
  return (
    <tr>
      <td colSpan={colSpan} className="px-4 py-12 text-center text-muted-foreground">
        <div className="flex flex-col items-center gap-2">
          <svg className="h-12 w-12 text-muted-foreground/30" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <p className="text-sm">{message}</p>
        </div>
      </td>
    </tr>
  )
}

function LoadingState({ colSpan }: { colSpan: number }) {
  return (
    <tr>
      <td colSpan={colSpan} className="px-4 py-8">
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-10 animate-pulse bg-muted rounded" />
          ))}
        </div>
      </td>
    </tr>
  )
}

export function DataTable<T>({
  columns,
  data,
  keyExtractor,
  loading = false,
  emptyMessage = "No data available",
  onSort,
  onFilter,
  onRowClick,
  className,
  showPagination = true,
  pageSize = 10,
  pageSizeOptions = [10, 25, 50, 100],
}: DataTableProps<T>) {
  const [sortConfig, setSortConfig] = React.useState<{ key: string; direction: "asc" | "desc" } | null>(null)
  const [filters, setFilters] = React.useState<Record<string, string>>({})
  const [currentPage, setCurrentPage] = React.useState(1)
  const [localPageSize, setLocalPageSize] = React.useState(pageSize)

  const handleSort = (key: string) => {
    if (!columns.find((c) => c.key === key)?.sortable) return

    setSortConfig((prev) => {
      if (prev?.key === key) {
        return { key, direction: prev.direction === "asc" ? "desc" : "asc" }
      }
      return { key, direction: "asc" }
    })
    setCurrentPage(1)
    const newDirection = sortConfig?.key === key && sortConfig.direction === "asc" ? "desc" : "asc"
    onSort?.(key, newDirection)
  }

  const handleFilter = (key: string, value: string) => {
    setFilters((prev) => ({ ...prev, [key]: value }))
    setCurrentPage(1)
    onFilter?.({ ...filters, [key]: value })
  }

  const handleFilterChange = (key: string, value: string) => {
    setFilters((prev) => ({ ...prev, [key]: value }))
  }

  const sortedData = React.useMemo(() => {
    if (!sortConfig) return data
    return [...data].sort((a, b) => {
      const aVal = (a as Record<string, unknown>)[sortConfig.key] as string | number | undefined
      const bVal = (b as Record<string, unknown>)[sortConfig.key] as string | number | undefined
      if (aVal == null && bVal == null) return 0
      if (aVal == null) return 1
      if (bVal == null) return -1
      if (aVal < bVal) return sortConfig.direction === "asc" ? -1 : 1
      if (aVal > bVal) return sortConfig.direction === "asc" ? 1 : -1
      return 0
    })
  }, [data, sortConfig])

  const filteredData = React.useMemo(() => {
    return sortedData.filter((row) => {
      return Object.entries(filters).every(([key, value]) => {
        if (!value) return true
        const cellValue = String((row as Record<string, unknown>)[key] ?? "").toLowerCase()
        return cellValue.includes(value.toLowerCase())
      })
    })
  }, [sortedData, filters])

  const totalPages = Math.ceil(filteredData.length / localPageSize)
  const paginatedData = showPagination
    ? filteredData.slice((currentPage - 1) * localPageSize, currentPage * localPageSize)
    : filteredData

  if (loading) {
    return (
      <div className={cn("rounded-xl border bg-card", className)}>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                {columns.map((col) => (
                  <th key={col.key} className="px-4 py-3 text-left text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                    {col.header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <LoadingState colSpan={columns.length} />
            </tbody>
          </table>
        </div>
      </div>
    )
  }

  return (
    <div className={cn("rounded-xl border bg-card", className)}>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-border/50">
              {columns.map((column) => (
                <ColumnHeader
                  key={column.key}
                  column={column}
                  sortConfig={sortConfig}
                  onSort={handleSort}
                  onFilter={handleFilter}
                  filterValue={filters[column.key] || ""}
                  onFilterChange={(value) => handleFilterChange(column.key, value)}
                />
              ))}
            </tr>
          </thead>
          <tbody>
            {paginatedData.length === 0 ? (
              <EmptyState message={emptyMessage} colSpan={columns.length} />
            ) : (
              paginatedData.map((row, index) => (
                <TableRow
                  key={keyExtractor(row)}
                  row={row}
                  columns={columns}
                  index={index}
                  onClick={onRowClick}
                />
              ))
            )}
          </tbody>
        </table>
      </div>

      {showPagination && totalPages > 1 && (
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-4 border-t border-border/50">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <span>Showing {(currentPage - 1) * localPageSize + 1} to {Math.min(currentPage * localPageSize, filteredData.length)} of {filteredData.length} results</span>
          </div>
          <div className="flex items-center gap-2">
            <select
              value={localPageSize}
              onChange={(e) => setLocalPageSize(Number(e.target.value))}
              className="h-8 rounded border border-input bg-background px-2 py-1 text-sm focus:outline-none focus:ring-1 focus:ring-ring"
            >
              {pageSizeOptions.map((size) => (
                <option key={size} value={size}>
                  {size} per page
                </option>
              ))}
            </select>
            <div className="flex items-center gap-1">
              <Button
                variant="outline"
                size="icon"
                onClick={() => setCurrentPage(1)}
                disabled={currentPage === 1}
                aria-label="First page"
              >
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
                </svg>
              </Button>
              <Button
                variant="outline"
                size="icon"
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                disabled={currentPage === 1}
                aria-label="Previous page"
              >
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                </svg>
              </Button>
              <span className="w-12 text-center text-sm">
                {currentPage} / {totalPages}
              </span>
              <Button
                variant="outline"
                size="icon"
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                disabled={currentPage === totalPages}
                aria-label="Next page"
              >
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </Button>
              <Button
                variant="outline"
                size="icon"
                onClick={() => setCurrentPage(totalPages)}
                disabled={currentPage === totalPages}
                aria-label="Last page"
              >
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 5l7 7-7 7m-8-14l7 7-7 7" />
                </svg>
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}