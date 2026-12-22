import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { FailureExplorerPage } from './pages/FailureExplorerPage';
import { LanguageConsistencyPage } from './pages/LanguageConsistencyPage';
import { MitigationPage } from './pages/MitigationPage';
import { ResultsPage } from './pages/ResultsPage';
import { RunsPage } from './pages/RunsPage';
import { VerifierAccuracyPage } from './pages/VerifierAccuracyPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/runs" replace />} />
          <Route path="/runs" element={<RunsPage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route path="/runs/:runId/results" element={<ResultsPage />} />
          <Route path="/failures" element={<FailureExplorerPage />} />
          <Route path="/languages" element={<LanguageConsistencyPage />} />
          <Route path="/verifier" element={<VerifierAccuracyPage />} />
          <Route path="/mitigation" element={<MitigationPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
