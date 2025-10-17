import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Dashboard.css';

export default function Dashboard({ wsConnection }) {
  const [systemStatus, setSystemStatus] = useState(null);
  const [securityStatus, setSecurityStatus] = useState(null);
  const [automationStatus, setAutomationStatus] = useState(null);

  useEffect(() => {
    fetchSystemStatus();
    
    const interval = setInterval(fetchSystemStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchSystemStatus = async () => {
    try {
      const [system, security, automation] = await Promise.all([
        axios.get('http://localhost:8000/api/status'),
        axios.get('http://localhost:8000/api/security/status'),
        axios.get('http://localhost:8000/api/automation/status')
      ]);

      setSystemStatus(system.data);
      setSecurityStatus(security.data);
      setAutomationStatus(automation.data);
    } catch (error) {
      console.error('Error fetching status:', error);
    }
  };

  return (
    <div className="dashboard">
      <div className="dashboard-grid">
        {/* System Status Card */}
        <div className="dashboard-card">
          <h2>System Status</h2>
          {systemStatus && (
            <div className="card-content">
              <div className="status-item">
                <span>Status:</span>
                <span className="status-value">{systemStatus.status}</span>
              </div>
              {Object.entries(systemStatus.modules || {}).map(([key, value]) => (
                <div key={key} className="status-item">
                  <span>{key}:</span>
                  <span className="status-badge">{value}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Security Card */}
        <div className="dashboard-card">
          <h2>Security</h2>
          {securityStatus && (
            <div className="card-content">
              <div className="status-item">
                <span>Cameras:</span>
                <span>{securityStatus.cameras?.active || 0}/{securityStatus.cameras?.total || 0}</span>
              </div>
              <div className="status-item">
                <span>Intrusion Detection:</span>
                <span className={securityStatus.intrusion_detection?.armed ? 'status-armed' : 'status-disarmed'}>
                  {securityStatus.intrusion_detection?.armed ? 'ARMED' : 'DISARMED'}
                </span>
              </div>
              <div className="status-item">
                <span>Lockdown:</span>
                <span>{securityStatus.lockdown ? 'ACTIVE' : 'INACTIVE'}</span>
              </div>
            </div>
          )}
        </div>

        {/* Automation Card */}
        <div className="dashboard-card">
          <h2>Automation</h2>
          {automationStatus && (
            <div className="card-content">
              <div className="status-item">
                <span>Devices:</span>
                <span>{automationStatus.devices || 0}</span>
              </div>
              <div className="status-item">
                <span>Scenes:</span>
                <span>{automationStatus.scenes || 0}</span>
              </div>
              <div className="status-item">
                <span>Automations:</span>
                <span>{automationStatus.automations || 0}</span>
              </div>
            </div>
          )}
        </div>

        {/* Quick Actions Card */}
        <div className="dashboard-card">
          <h2>Quick Actions</h2>
          <div className="card-content">
            <button className="action-button">Turn On Lights</button>
            <button className="action-button">Lock Doors</button>
            <button className="action-button">Arm Security</button>
            <button className="action-button">Good Night Scene</button>
          </div>
        </div>
      </div>
    </div>
  );
}
