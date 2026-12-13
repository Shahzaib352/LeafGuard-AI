import { useCallback, useEffect, useState } from "react";

import { apiGet } from "./api.js";

const PAGE_SIZE = 20;

// Loads the admin's account list with search, filters and pages (AP-02).
// filters: { search, role, status }
export function useAccountList(filters) {
  const [page, setPage] = useState(1);
  const [data, setData] = useState({ results: [], count: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [reloadKey, setReloadKey] = useState(0);

  // Go back to page 1 when the search or filters change.
  const { search, role, status } = filters;
  useEffect(() => setPage(1), [search, role, status]);

  useEffect(() => {
    const params = new URLSearchParams({ page: String(page) });
    if (search.trim()) params.set("search", search.trim());
    if (role) params.set("role", role);
    if (status) params.set("status", status);

    let cancelled = false;
    setLoading(true);
    // Wait a moment after typing before searching.
    const timer = setTimeout(() => {
      apiGet(`/api/admin/users/?${params}`)
        .then((result) => !cancelled && (setData(result), setError(null)))
        .catch((err) => !cancelled && setError(err))
        .finally(() => !cancelled && setLoading(false));
    }, 300);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [search, role, status, page, reloadKey]);

  const reload = useCallback(() => setReloadKey((k) => k + 1), []);
  const replace = useCallback(
    (updated) => setData((d) => ({ ...d, results: d.results.map((a) => (a.id === updated.id ? updated : a)) })),
    []
  );

  const remove = useCallback(
    (id) => setData((d) => ({ ...d, count: Math.max(0, d.count - 1), results: d.results.filter((a) => a.id !== id) })),
    []
  );

  const pages = Math.max(1, Math.ceil(data.count / PAGE_SIZE));
  return { ...data, page, pages, setPage, loading, error, reload, replace, remove };
}
