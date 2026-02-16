import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Shield, AlertTriangle, Activity, Server } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function App() {
    const [alerts, setAlerts] = useState([]);
    const [metrics, setMetrics] = useState([]);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const alertsRes = await axios.get('http://localhost:8000/alerts');
                setAlerts(alertsRes.data);

                const metricsRes = await axios.get('http://localhost:8000/metrics');
                // Transform metrics for chart
                const chartData = metricsRes.data.map(m => ({
                    time: new Date(m.timestamp).toLocaleTimeString(),
                    cpu: m.cpu_percent,
                    memory: m.memory_percent
                })).reverse();
                setMetrics(chartData);

            } catch (error) {
                console.error("Error fetching data", error);
            }
        };

        fetchData();
        const interval = setInterval(fetchData, 3000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="min-h-screen p-8 font-sans">
            <header className="mb-8 flex items-center gap-4">
                <Shield className="w-12 h-12 text-blue-500" />
                <div>
                    <h1 className="text-3xl font-bold text-white">Cyber Defense Dashboard</h1>
                    <p className="text-slate-400">Real-time distributed network monitoring and AI response</p>
                </div>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <StatusCard title="System Status" value="Active" icon={<Activity />} color="text-green-500" />
                <StatusCard title="Active Agents" value="1" icon={<Server />} color="text-blue-500" />
                <StatusCard title="Total Alerts" value={alerts.length} icon={<AlertTriangle />} color="text-yellow-500" />
                <StatusCard title="Threat Level" value={alerts.length > 5 ? "High" : "Low"} icon={<Shield />} color={alerts.length > 5 ? "text-red-500" : "text-green-500"} />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
                    <h2 className="text-xl font-semibold mb-4 text-white">System Performance</h2>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={metrics}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                                <XAxis dataKey="time" stroke="#94a3b8" />
                                <YAxis stroke="#94a3b8" />
                                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: 'none' }} />
                                <Line type="monotone" dataKey="cpu" stroke="#3b82f6" strokeWidth={2} dot={false} />
                                <Line type="monotone" dataKey="memory" stroke="#10b981" strokeWidth={2} dot={false} />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="bg-slate-800 p-6 rounded-xl border border-slate-700">
                    <h2 className="text-xl font-semibold mb-4 text-white">Recent Security Alerts</h2>
                    <div className="space-y-4 max-h-64 overflow-y-auto pr-2">
                        {alerts.length === 0 ? (
                            <p className="text-slate-400">No alerts detected.</p>
                        ) : (
                            alerts.map((alert) => (
                                <div key={alert.id} className="p-4 bg-slate-900/50 rounded-lg border border-slate-700 flex items-start gap-4">
                                    <AlertTriangle className="w-5 h-5 text-red-500 mt-1 shrink-0" />
                                    <div>
                                        <div className="flex justify-between items-center mb-1">
                                            <span className="font-semibold text-red-400">{alert.type}</span>
                                            <span className="text-xs text-slate-500">{new Date(alert.timestamp).toLocaleTimeString()}</span>
                                        </div>
                                        <p className="text-sm text-slate-300">{alert.message}</p>
                                        <div className="mt-2 text-xs font-mono text-slate-500">
                                            Src: {alert.source_ip} &rarr; Dst: {alert.destination_ip}
                                        </div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

function StatusCard({ title, value, icon, color }) {
    return (
        <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 flex items-center justify-between">
            <div>
                <h3 className="text-slate-400 text-sm font-medium mb-1">{title}</h3>
                <p className={`text-2xl font-bold ${color}`}>{value}</p>
            </div>
            <div className={`p-3 bg-slate-700/50 rounded-lg ${color}`}>
                {React.cloneElement(icon, { size: 24 })}
            </div>
        </div>
    );
}

export default App;
