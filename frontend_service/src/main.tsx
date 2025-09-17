import { createRoot } from 'react-dom/client'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
// import { StrictMode } from 'react'

import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import StoreList from './pages/StoreList'
import CrawlManager from './pages/CrawlManager'

import './index.css'

// Khởi tạo API config
import './api/config'

createRoot(document.getElementById('root')!).render(
  // <StrictMode>
    <Router>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="stores" element={<StoreList />} />
          <Route path="crawl" element={<CrawlManager />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Router>
  // </StrictMode>
)
