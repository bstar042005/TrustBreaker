import { useCallback, useEffect, useState } from 'react';
import { getBenchmarks, getModels, listRuns, startRun } from '../services/api';

export function useRuns() {
  const [runs, setRuns] = useState([]);
  const [models, setModels] = useState([]);
  const [benchmarks, setBenchmarks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [runsRes, modelsRes, benchmarksRes] = await Promise.all([
        listRuns(),
        getModels(),
        getBenchmarks(),
      ]);
      setRuns(runsRes.runs || []);
      setModels(modelsRes.models || []);
      setBenchmarks(benchmarksRes.items || []);
    } catch (err) {
      setError(err.message || 'Failed to load runs data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const createRun = useCallback(
    async ({ models: selectedModels, benchmark_ids }) => {
      const created = await startRun({ models: selectedModels, benchmark_ids });
      await refresh();
      return created;
    },
    [refresh],
  );

  return { runs, models, benchmarks, loading, error, refresh, createRun };
}
