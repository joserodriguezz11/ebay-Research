        import React, { useState } from 'react';
        import { Search, Download, Loader2, AlertCircle, CheckCircle2, Package } from 'lucide-react';

        const EbaySearchApp = () => {
        const [searchTerm, setSearchTerm] = useState('');
        const [resultLimit, setResultLimit] = useState(20);
        const [isSearching, setIsSearching] = useState(false);
        const [results, setResults] = useState(null);
        const [error, setError] = useState(null);
        const [exportStatus, setExportStatus] = useState(null);

        const handleSearch = async () => {
            if (!searchTerm.trim()) {
            setError('Please enter a search term');
            return;
            }

            setIsSearching(true);
            setError(null);
            setExportStatus(null);

            try {
            // Call your Python backend API
            const response = await fetch('http://localhost:5000/api/search', {
                method: 'POST',
                headers: {
                'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                query: searchTerm,
                limit: resultLimit
                })
            });

            if (!response.ok) {
                throw new Error('Search failed');
            }

            const data = await response.json();
            setResults(data);
            } catch (err) {
            setError('Failed to search eBay. Make sure the backend server is running.');
            console.error(err);
            } finally {
            setIsSearching(false);
            }
        };

        const handleExport = async (format) => {
            if (!results) return;

            setExportStatus(`Exporting to ${format.toUpperCase()}...`);

            try {
            const response = await fetch('http://localhost:5000/api/export', {
                method: 'POST',
                headers: {
                'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                data: results,
                format: format,
                filename: `ebay_${searchTerm.replace(/\s+/g, '_')}_results.${format === 'excel' ? 'xlsx' : 'csv'}`
                })
            });

            if (!response.ok) {
                throw new Error('Export failed');
            }

            // Download the file
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `ebay_${searchTerm.replace(/\s+/g, '_')}_results.${format === 'excel' ? 'xlsx' : 'csv'}`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            setExportStatus(`✓ Successfully exported to ${format.toUpperCase()}!`);
            setTimeout(() => setExportStatus(null), 3000);
            } catch (err) {
            setExportStatus(`✗ Failed to export to ${format.toUpperCase()}`);
            console.error(err);
            }
        };

        return (
            <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
            <div className="max-w-6xl mx-auto">
                {/* Header */}
                <div className="text-center mb-8">
                <div className="flex items-center justify-center gap-3 mb-4">
                    <Package className="w-12 h-12 text-indigo-600" />
                    <h1 className="text-4xl font-bold text-gray-800">eBay Search Tool</h1>
                </div>
                <p className="text-gray-600">Search eBay and export results to Excel or CSV</p>
                </div>

                {/* Search Card */}
                <div className="bg-white rounded-xl shadow-lg p-8 mb-6">
                <div className="space-y-4">
                    {/* Search Input */}
                    <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                        Search Term
                    </label>
                    <div className="relative">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                        <input
                        type="text"
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                        placeholder="e.g., drone, laptop, camera..."
                        className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent outline-none"
                        />
                    </div>
                    </div>

                    {/* Result Limit */}
                    <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                        Number of Results
                    </label>
                    <select
                        value={resultLimit}
                        onChange={(e) => setResultLimit(Number(e.target.value))}
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent outline-none"
                    >
                        <option value={10}>10 results</option>
                        <option value={20}>20 results</option>
                        <option value={50}>50 results</option>
                        <option value={100}>100 results</option>
                        <option value={200}>200 results</option>
                    </select>
                    </div>

                    {/* Search Button */}
                    <button
                    onClick={handleSearch}
                    disabled={isSearching}
                    className="w-full bg-indigo-600 hover:bg-indigo-700 disabled:bg-gray-400 text-white font-semibold py-3 px-6 rounded-lg transition duration-200 flex items-center justify-center gap-2"
                    >
                    {isSearching ? (
                        <>
                        <Loader2 className="w-5 h-5 animate-spin" />
                        Searching...
                        </>
                    ) : (
                        <>
                        <Search className="w-5 h-5" />
                        Search eBay
                        </>
                    )}
                    </button>
                </div>

                {/* Error Message */}
                {error && (
                    <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
                    <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                    <p className="text-red-800">{error}</p>
                    </div>
                )}

                {/* Export Status */}
                {exportStatus && (
                    <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg flex items-start gap-3">
                    <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                    <p className="text-green-800">{exportStatus}</p>
                    </div>
                )}
                </div>

                {/* Results */}
                {results && results.itemSummaries && (
                <div className="bg-white rounded-xl shadow-lg p-8">
                    {/* Results Header */}
                    <div className="flex items-center justify-between mb-6">
                    <div>
                        <h2 className="text-2xl font-bold text-gray-800">Search Results</h2>
                        <p className="text-gray-600 mt-1">
                        Found {results.total} items • Showing {results.itemSummaries.length}
                        </p>
                    </div>
                    
                    {/* Export Buttons */}
                    <div className="flex gap-3">
                        <button
                        onClick={() => handleExport('excel')}
                        className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-lg transition duration-200 flex items-center gap-2"
                        >
                        <Download className="w-4 h-4" />
                        Export to Excel
                        </button>
                        <button
                        onClick={() => handleExport('csv')}
                        className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg transition duration-200 flex items-center gap-2"
                        >
                        <Download className="w-4 h-4" />
                        Export to CSV
                        </button>
                    </div>
                    </div>

                    {/* Items Grid */}
                    <div className="space-y-4 max-h-[600px] overflow-y-auto">
                    {results.itemSummaries.map((item, index) => (
                        <div key={item.itemId} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition duration-200">
                        <div className="flex gap-4">
                            {/* Item Number */}
                            <div className="flex-shrink-0 w-8 h-8 bg-indigo-100 rounded-full flex items-center justify-center">
                            <span className="text-sm font-semibold text-indigo-600">{index + 1}</span>
                            </div>

                            {/* Item Details */}
                            <div className="flex-1">
                            <h3 className="font-semibold text-gray-800 mb-2">{item.title}</h3>
                            
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                                <div>
                                <span className="text-gray-500">Price:</span>
                                <span className="ml-2 font-semibold text-green-600">
                                    ${item.price?.value} {item.price?.currency}
                                </span>
                                </div>
                                
                                <div>
                                <span className="text-gray-500">Condition:</span>
                                <span className="ml-2 font-medium">
                                    {item.condition}
                                </span>
                                </div>
                                
                                <div>
                                <span className="text-gray-500">Location:</span>
                                <span className="ml-2 font-medium">
                                    {item.itemLocation?.country}
                                </span>
                                </div>
                                
                                <div>
                                <span className="text-gray-500">Shipping:</span>
                                <span className="ml-2 font-medium">
                                    ${item.shippingOptions?.[0]?.shippingCost?.value || '0'}
                                </span>
                                </div>
                            </div>

                            <div className="mt-2">
                                <a
                                href={item.itemWebUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-indigo-600 hover:text-indigo-800 text-sm font-medium"
                                >
                                View on eBay →
                                </a>
                            </div>
                            </div>
                        </div>
                        </div>
                    ))}
                    </div>
                </div>
                )}
            </div>
            </div>
        );
        };

        export default EbaySearchApp;