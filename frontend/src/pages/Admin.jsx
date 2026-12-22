import { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import API from '../api';
import { useAuth } from '../context/AuthContext';

// The backend's own explanation if it sent one, else the fallback.
const errorText = (err, fallback) => {
    const detail = err?.response?.data?.detail;
    return `❌ ${typeof detail === 'string' ? detail : fallback}`;
};

export default function Admin() {
    const { user } = useAuth();
    const [denied, setDenied] = useState(false); // backend answered 403: logged in, but not an admin
    const [activeTab, setActiveTab] = useState('reports'); // reports | stores | settings
    const [reports, setReports] = useState(null);
    const [stores, setStores] = useState([]);
    const [settings, setSettings] = useState({ amazon_tracking_id: '', earnkaro_affiliate_id: '' });
    const [loadedSettings, setLoadedSettings] = useState(settings); // what the form showed before any edits
    const [loading, setLoading] = useState(true);
    const [message, setMessage] = useState(null); // { text, error } or null
    const [categoryFilter, setCategoryFilter] = useState('All');
    
    // Store edit modal state
    const [editingStore, setEditingStore] = useState(null);
    const [storeError, setStoreError] = useState('');
    const [storeForm, setStoreForm] = useState({
        store_name: '',
        affiliate_type: 'EarnKaro',
        affiliate_base_url: '',
        category: 'Marketplaces',
        priority: 80,
        status: true
    });

    // The backend decides who is an admin. Returns true if it said no.
    const handleDenied = (err) => {
        if (err?.response?.status !== 403) return false;
        setDenied(true);
        return true;
    };

    // Starting a new load cancels the previous one, so a late reply can't replace newer data.
    const currentTab = useRef(activeTab);
    const activeFetch = useRef(null);
    const storeChanges = useRef(0); // store on/off changes saved so far

    const fetchData = async () => {
        const tab = currentTab.current;
        activeFetch.current?.abort();
        const { signal } = (activeFetch.current = new AbortController());
        const changesAtStart = storeChanges.current;
        setLoading(true);
        try {
            if (tab === 'reports') {
                const res = await API.get('/api/affiliate/admin/reports', { signal });
                setReports(res.data);
            } else if (tab === 'stores') {
                const res = await API.get('/api/affiliate/admin/stores', { signal });
                // A store was switched on or off meanwhile, so this list may be out of date.
                if (storeChanges.current !== changesAtStart) return await fetchData();
                setStores(res.data);
            } else if (tab === 'settings') {
                const res = await API.get('/api/affiliate/admin/settings', { signal });
                const loaded = {
                    amazon_tracking_id: res.data.amazon_tracking_id || 'tolmolkebol-21',
                    earnkaro_affiliate_id: res.data.earnkaro_affiliate_id || ''
                };
                setSettings(loaded);
                setLoadedSettings(loaded);
            }
        } catch (err) {
            if (signal.aborted || handleDenied(err)) return;
            console.error('Error fetching admin data:', err);
            setMessage({ text: 'Failed to load dashboard data. Please verify backend is running.', error: true });
        } finally {
            if (!signal.aborted) setLoading(false);
        }
    };

    useEffect(() => {
        currentTab.current = activeTab;
        fetchData();
    }, [activeTab]);

    // Success messages disappear by themselves; errors stay until the next action.
    useEffect(() => {
        if (!message || message.error) return;
        const timer = setTimeout(() => setMessage(null), 4000);
        return () => clearTimeout(timer);
    }, [message]);

    const handleSaveSettings = async (e) => {
        e.preventDefault();
        // Send only the edited fields, so a page left open elsewhere can't undo the others.
        const changed = Object.fromEntries(
            Object.entries(settings).filter(([key, value]) => value !== loadedSettings[key])
        );
        if (Object.keys(changed).length === 0) {
            setMessage({ text: 'No changes to save.' });
            return;
        }
        try {
            await API.post('/api/affiliate/admin/settings', changed);
            setLoadedSettings(prev => ({ ...prev, ...changed }));
            setMessage({ text: '✅ Affiliate tracking IDs updated successfully.' });
        } catch (err) {
            if (handleDenied(err)) return;
            setMessage({ text: errorText(err, 'Failed to update settings.'), error: true });
        }
    };

    const handleToggleStore = async (id, currentStatus) => {
        try {
            await API.post(`/api/affiliate/admin/stores/${id}/toggle?status=${!currentStatus}`);
            storeChanges.current += 1;
            setStores(prev => prev.map(s => s.id === id ? { ...s, status: !currentStatus } : s));
            setMessage(null);
        } catch (err) {
            if (handleDenied(err)) return;
            // The change may have been saved even though the reply was lost: show the real status.
            storeChanges.current += 1;
            if (currentTab.current === 'stores') fetchData();
            setMessage({ text: errorText(err, 'Failed to update store status.'), error: true });
        }
    };

    const handleSaveStore = async (e) => {
        e.preventDefault();
        setStoreError('');
        const name = storeForm.store_name.trim();
        if (!name) {
            setStoreError('❌ Enter a store name.');
            return;
        }
        // Adding is an upsert by name, so it must not overwrite an existing store.
        if (editingStore.isNew && stores.some(s => s.store_name.trim().toLowerCase() === name.toLowerCase())) {
            setStoreError(`❌ ${name} already exists. Use Edit in the store list instead.`);
            return;
        }
        try {
            if (editingStore.isNew) {
                await API.post('/api/affiliate/admin/stores', storeForm);
            } else {
                await API.put(`/api/affiliate/admin/stores/${editingStore.id}`, storeForm);
            }
            setEditingStore(null);
            fetchData();
            setMessage({ text: `✅ Store ${name} saved successfully.` });
        } catch (err) {
            if (handleDenied(err)) return;
            setStoreError(errorText(err, 'Failed to save store details.'));
        }
    };

    const openEditModal = (store = null) => {
        setStoreError('');
        if (store) {
            setEditingStore(store);
            setStoreForm({
                store_name: store.store_name,
                affiliate_type: store.affiliate_type,
                affiliate_base_url: store.affiliate_base_url,
                category: store.category || 'Marketplaces',
                priority: store.priority ?? 80,
                status: store.status
            });
        } else {
            setEditingStore({ isNew: true });
            setStoreForm({
                store_name: '',
                affiliate_type: 'EarnKaro',
                affiliate_base_url: 'https://',
                category: 'Marketplaces',
                priority: 80,
                status: true
            });
        }
    };

    const filteredStores = categoryFilter === 'All'
        ? stores
        : stores.filter(s => (s.category || 'Marketplaces').toLowerCase() === categoryFilter.toLowerCase());

    const categories = ['All', 'Marketplaces', 'Electronics', 'Health', 'Beauty', 'Fashion', 'Grocery', 'Home', 'Sports', 'Baby'];

    if (denied) {
        return (
            <div className="auth-page">
                <div className="auth-card">
                    <div className="auth-header">
                        <span className="auth-icon">🚫</span>
                        <h2>Not allowed</h2>
                        <p>{user?.email} is logged in, but this account can't use the admin dashboard.</p>
                    </div>
                    <p className="auth-footer">
                        Site owner? Your user ID is <code>{user?.id}</code>
                    </p>
                    <p className="auth-footer"><Link to="/">Back to search</Link></p>
                </div>
            </div>
        );
    }

    return (
        <div className="admin-container">
            <div className="admin-header">
                <div>
                    <h1 className="admin-title">⚡ Affiliate Architecture & Revenue Dashboard</h1>
                    <p className="admin-subtitle">Manage 90+ EarnKaro partner merchants, track commissions, and configure network routing.</p>
                </div>
                <div className="admin-tabs">
                    <button
                        className={`tab-btn ${activeTab === 'reports' ? 'tab-btn--active' : ''}`}
                        onClick={() => setActiveTab('reports')}
                    >
                        📊 Click & Revenue Reports
                    </button>
                    <button
                        className={`tab-btn ${activeTab === 'stores' ? 'tab-btn--active' : ''}`}
                        onClick={() => setActiveTab('stores')}
                    >
                        🏬 Store Directory ({stores.length || 97})
                    </button>
                    <button
                        className={`tab-btn ${activeTab === 'settings' ? 'tab-btn--active' : ''}`}
                        onClick={() => setActiveTab('settings')}
                    >
                        ⚙️ Affiliate IDs
                    </button>
                </div>
            </div>

            {message && (
                <div className={`admin-banner ${message.error ? 'admin-banner--error' : ''}`} role={message.error ? 'alert' : 'status'}>
                    {message.text}
                </div>
            )}

            {loading ? (
                <div className="loading-state">
                    <div className="spinner"></div>
                    <p>Loading affiliate metrics...</p>
                </div>
            ) : (
                <div className="admin-content">
                    {activeTab === 'reports' && reports && (
                        <div className="reports-section">
                            <div className="kpi-grid">
                                <div className="kpi-card">
                                    <span className="kpi-label">Total Clicks Tracked</span>
                                    <span className="kpi-value">{reports.total_clicks}</span>
                                    <span className="kpi-sub">Across verified product buy links</span>
                                </div>
                                <div className="kpi-card kpi-card--green">
                                    <span className="kpi-label">Estimated Revenue</span>
                                    <span className="kpi-value">₹{reports.revenue_dashboard?.total_estimated_revenue?.toFixed(2) || '0.00'}</span>
                                    <span className="kpi-sub">Based on average network EPCs</span>
                                </div>
                                <div className="kpi-card">
                                    <span className="kpi-label">Active Merchants</span>
                                    <span className="kpi-value">{reports.active_stores} / 97</span>
                                    <span className="kpi-sub">EarnKaro partner stores enabled</span>
                                </div>
                                <div className="kpi-card">
                                    <span className="kpi-label">Avg Earnings Per Click</span>
                                    <span className="kpi-value">{reports.revenue_dashboard?.avg_epc || '₹10.50'}</span>
                                    <span className="kpi-sub">Conversion Rate: {reports.revenue_dashboard?.conversion_rate || '18.4%'}</span>
                                </div>
                            </div>

                            <div className="reports-grid">
                                <div className="report-card">
                                    <h3>🌐 Clicks by Affiliate Network</h3>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Network Provider</th>
                                                <th>Clicks</th>
                                                <th>Estimated Revenue</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {reports.clicks_by_network?.map((row, idx) => (
                                                <tr key={idx}>
                                                    <td><strong>{row.network}</strong></td>
                                                    <td>{row.clicks}</td>
                                                    <td className="price-text">₹{row.estimated_revenue?.toFixed(2)}</td>
                                                </tr>
                                            ))}
                                            {(!reports.clicks_by_network || reports.clicks_by_network.length === 0) && (
                                                <tr><td colSpan="3" className="empty-row">No click data yet. Search and click Buy Now!</td></tr>
                                            )}
                                        </tbody>
                                    </table>
                                </div>

                                <div className="report-card">
                                    <h3>🏬 Top Performing Stores</h3>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Store Name</th>
                                                <th>Clicks</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {reports.clicks_by_store?.map((row, idx) => (
                                                <tr key={idx}>
                                                    <td>{row.store}</td>
                                                    <td><span className="badge-count">{row.clicks}</span></td>
                                                </tr>
                                            ))}
                                            {(!reports.clicks_by_store || reports.clicks_by_store.length === 0) && (
                                                <tr><td colSpan="2" className="empty-row">No store clicks recorded yet.</td></tr>
                                            )}
                                        </tbody>
                                    </table>
                                </div>
                            </div>

                            <div className="reports-grid" style={{ marginTop: '20px' }}>
                                <div className="report-card">
                                    <h3>📦 Most Clicked Products</h3>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Product Name</th>
                                                <th>Store</th>
                                                <th>Category</th>
                                                <th>Clicks</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {reports.top_products?.map((row, idx) => (
                                                <tr key={idx}>
                                                    <td><strong>{row.product}</strong></td>
                                                    <td>{row.store}</td>
                                                    <td><span className="category-pill--table">{row.category}</span></td>
                                                    <td>{row.clicks}</td>
                                                </tr>
                                            ))}
                                            {(!reports.top_products || reports.top_products.length === 0) && (
                                                <tr><td colSpan="4" className="empty-row">No product click records yet.</td></tr>
                                            )}
                                        </tbody>
                                    </table>
                                </div>

                                <div className="report-card">
                                    <h3>📂 Category Distribution</h3>
                                    <table className="admin-table">
                                        <thead>
                                            <tr>
                                                <th>Product Category</th>
                                                <th>Clicks</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {reports.top_categories?.map((row, idx) => (
                                                <tr key={idx}>
                                                    <td><strong>{row.category}</strong></td>
                                                    <td>{row.clicks}</td>
                                                </tr>
                                            ))}
                                            {(!reports.top_categories || reports.top_categories.length === 0) && (
                                                <tr><td colSpan="2" className="empty-row">No category clicks recorded yet.</td></tr>
                                            )}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    )}

                    {activeTab === 'stores' && (
                        <div className="stores-section">
                            <div className="stores-toolbar">
                                <div className="category-filters">
                                    {categories.map(cat => (
                                        <button
                                            key={cat}
                                            className={`pill-btn ${categoryFilter === cat ? 'pill-btn--active' : ''}`}
                                            onClick={() => setCategoryFilter(cat)}
                                        >
                                            {cat}
                                        </button>
                                    ))}
                                </div>
                                <button className="btn-primary btn-add-store" onClick={() => openEditModal()}>
                                    + Add New Store
                                </button>
                            </div>

                            <div className="table-responsive">
                                <table className="admin-table stores-table">
                                    <thead>
                                        <tr>
                                            <th>Store Name</th>
                                            <th>Category</th>
                                            <th>Affiliate Network</th>
                                            <th>EarnKaro Profit Link</th>
                                            <th>Priority</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {filteredStores.map(store => (
                                            <tr key={store.id} className={!store.status ? 'row--disabled' : ''}>
                                                <td><strong>{store.store_name}</strong></td>
                                                <td><span className="category-pill--table">{store.category || 'Marketplaces'}</span></td>
                                                <td>
                                                    <span className={`network-badge network--${store.affiliate_type?.toLowerCase()}`}>
                                                        {store.affiliate_type}
                                                    </span>
                                                </td>
                                                <td className="url-cell"><code>{store.affiliate_base_url}</code></td>
                                                <td>{store.priority}</td>
                                                <td>
                                                    <button
                                                        className={`status-toggle ${store.status ? 'toggle--enabled' : 'toggle--disabled'}`}
                                                        onClick={() => handleToggleStore(store.id, store.status)}
                                                        title="Click to enable/disable"
                                                    >
                                                        {store.status ? '● Enabled' : '○ Disabled'}
                                                    </button>
                                                </td>
                                                <td>
                                                    <button className="btn-edit" onClick={() => openEditModal(store)}>
                                                        Edit
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    )}

                    {activeTab === 'settings' && (
                        <div className="settings-section">
                            <div className="settings-card">
                                <h2>🛡️ Affiliate Tracking Configuration</h2>
                                <p>Set your primary tracking tags for automatic link generation across all physical product buttons.</p>
                                
                                <form onSubmit={handleSaveSettings} className="settings-form">
                                    <div className="form-group">
                                        <label>Amazon Associates Tracking ID (`tag=...`)</label>
                                        <input
                                            type="text"
                                            value={settings.amazon_tracking_id}
                                            onChange={e => setSettings({ ...settings, amazon_tracking_id: e.target.value })}
                                            placeholder="e.g. tolmolkebol-21"
                                            className="form-input"
                                        />
                                        <span className="form-help">Legacy — Amazon is not in the current partner directory (no EarnKaro link). Kept for future use.</span>
                                    </div>

                                    <div className="form-group">
                                        <label>EarnKaro Affiliate ID (`id=...`)</label>
                                        <input
                                            type="text"
                                            value={settings.earnkaro_affiliate_id}
                                            onChange={e => setSettings({ ...settings, earnkaro_affiliate_id: e.target.value })}
                                            placeholder="e.g. 1234567"
                                            className="form-input"
                                        />
                                        <span className="form-help">Buy Now buttons use your pre-generated EarnKaro profit links (bitli.in / fktr.in / myntr.it / ajiio.in) stored per store in the Store Directory.</span>
                                    </div>

                                    <button type="submit" className="btn-primary btn-save-settings">
                                        Save Tracking Configuration
                                    </button>
                                </form>
                            </div>
                        </div>
                    )}
                </div>
            )}

            {editingStore && (
                <div className="modal-overlay">
                    <div className="modal-content">
                        <h2>{editingStore.isNew ? 'Add New Physical Store' : `Edit Store: ${editingStore.store_name}`}</h2>
                        <form onSubmit={handleSaveStore} className="modal-form">
                            <div className="form-group">
                                <label>Store Name</label>
                                <input
                                    type="text"
                                    value={storeForm.store_name}
                                    onChange={e => setStoreForm({ ...storeForm, store_name: e.target.value })}
                                    required
                                    disabled={!editingStore.isNew}
                                    className="form-input"
                                />
                            </div>
                            <div className="form-group">
                                <label>Product Category</label>
                                <select
                                    value={storeForm.category}
                                    onChange={e => setStoreForm({ ...storeForm, category: e.target.value })}
                                    className="form-input"
                                >
                                    {categories.filter(c => c !== 'All').map(c => (
                                        <option key={c} value={c}>{c}</option>
                                    ))}
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Affiliate Network Engine</label>
                                <select
                                    value={storeForm.affiliate_type}
                                    onChange={e => setStoreForm({ ...storeForm, affiliate_type: e.target.value })}
                                    className="form-input"
                                >
                                    <option value="EarnKaro">EarnKaro (Default for 49 stores)</option>
                                    <option value="Amazon">Amazon Associates (Amazon Only)</option>
                                    <option value="Impact">Impact Network</option>
                                    <option value="Admitad">Admitad India</option>
                                    <option value="CJ">Commission Junction (CJ)</option>
                                    <option value="Rakuten">Rakuten Advertising</option>
                                    <option value="Direct">Direct URL (No Affiliate ID)</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>EarnKaro Profit Link (Buy Now target)</label>
                                <input
                                    type="url"
                                    value={storeForm.affiliate_base_url}
                                    onChange={e => setStoreForm({ ...storeForm, affiliate_base_url: e.target.value })}
                                    required
                                    placeholder="https://bitli.in/XXXXXXX"
                                    className="form-input"
                                />
                            </div>
                            <div className="form-group">
                                <label>Priority Score (1-100)</label>
                                <input
                                    type="number"
                                    value={storeForm.priority}
                                    onChange={e => setStoreForm({ ...storeForm, priority: parseInt(e.target.value) || 0 })}
                                    className="form-input"
                                />
                            </div>
                            {storeError && <div className="admin-banner admin-banner--error" role="alert">{storeError}</div>}
                            <div className="modal-actions">
                                <button type="button" className="btn-secondary" onClick={() => setEditingStore(null)}>Cancel</button>
                                <button type="submit" className="btn-primary">Save Store</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
