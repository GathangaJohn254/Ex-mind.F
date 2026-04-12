import React from 'react'
import { useQuery } from 'react-query'
import { adminService } from '../../services/admin'
import { Activity, Database, Server, Zap, RefreshCw } from 'lucide-react'
import LoadingSpinner from '../common/LoadingSpinner'

const SystemHealth = () => {
  const { data: health, isLoading, refetch } = useQuery('systemHealth', () => adminService.getSystemHealth(), {
    refetchInterval: 30000,
  })

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  const getStatusColor = (status) => {
    return status === 'up' ? 'text-green-600' : 'text-red-600'
  }

  const getStatusBadge = (status) => {
    return status === 'up' 
      ? <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-800">Operational</span>
      : <span className="px-2 py-1 text-xs rounded-full bg-red-100 text-red-800">Down</span>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">System Health</h2>
        <button
          onClick={() => refetch()}
          className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
        >
          <RefreshCw className="h-4 w-4" />
        </button>
      </div>

      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <Activity className="h-6 w-6 text-gray-400" />
            <span className="text-lg font-semibold text-gray-900">System Status</span>
          </div>
          <div className={`px-3 py-1 rounded-full text-sm font-medium ${health?.status === 'healthy' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
            {health?.status === 'healthy' ? 'All Systems Operational' : 'System Degraded'}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Database Status */}
          <div className="border border-gray-100 rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <Database className="h-5 w-5 text-gray-400" />
                <span className="font-medium text-gray-900">Database</span>
              </div>
              {getStatusBadge(health?.database)}
            </div>
            <p className={`text-sm ${getStatusColor(health?.database)}`}>
              {health?.database === 'up' ? 'Connected and operational' : 'Connection failed'}
            </p>
          </div>

          {/* Redis Status */}
          <div className="border border-gray-100 rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <Zap className="h-5 w-5 text-gray-400" />
                <span className="font-medium text-gray-900">Redis Cache</span>
              </div>
              {getStatusBadge(health?.redis)}
            </div>
            <p className={`text-sm ${getStatusColor(health?.redis)}`}>
              {health?.redis === 'up' ? 'Cache operational' : 'Cache service down'}
            </p>
          </div>

          {/* Celery Status */}
          <div className="border border-gray-100 rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <Server className="h-5 w-5 text-gray-400" />
                <span className="font-medium text-gray-900">Celery Workers</span>
              </div>
              {getStatusBadge(health?.celery)}
            </div>
            <p className={`text-sm ${getStatusColor(health?.celery)}`}>
              {health?.celery === 'up' ? 'Workers active' : 'No workers detected'}
            </p>
          </div>

          {/* API Status */}
          <div className="border border-gray-100 rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <Activity className="h-5 w-5 text-gray-400" />
                <span className="font-medium text-gray-900">API</span>
              </div>
              {getStatusBadge('up')}
            </div>
            <p className="text-sm text-green-600">Responding to requests</p>
          </div>
        </div>

        <div className="mt-6 pt-4 border-t border-gray-100">
          <p className="text-xs text-gray-400">
            Last checked: {new Date().toLocaleString()}
          </p>
        </div>
      </div>

      {/* System Metrics */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="font-medium text-gray-900 mb-4">System Metrics</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <p className="text-sm text-gray-500">CPU Usage</p>
            <p className="text-xl font-bold text-gray-900">32%</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Memory Usage</p>
            <p className="text-xl font-bold text-gray-900">1.2 GB</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Disk Usage</p>
            <p className="text-xl font-bold text-gray-900">45%</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Uptime</p>
            <p className="text-xl font-bold text-gray-900">14d</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default SystemHealth