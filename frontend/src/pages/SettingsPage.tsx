import { useState } from 'react'
import './SettingsPage.css'

export default function SettingsPage() {
  const [settings, setSettings] = useState({
    notifications: true,
    emailUpdates: false,
    darkMode: false
  })

  const handleSettingChange = (key: string, value: boolean) => {
    setSettings({ ...settings, [key]: value })
  }

  return (
    <div className="settings-page">
      <h2>Settings</h2>
      
      <div className="settings-section">
        <h3>Preferences</h3>
        
        <div className="setting-item">
          <div className="setting-info">
            <label htmlFor="notifications">Enable Notifications</label>
            <p className="setting-description">Receive notifications about order updates</p>
          </div>
          <div className="setting-control">
            <input
              type="checkbox"
              id="notifications"
              checked={settings.notifications}
              onChange={(e) => handleSettingChange('notifications', e.target.checked)}
              data-testid="setting-notifications"
            />
          </div>
        </div>

        <div className="setting-item">
          <div className="setting-info">
            <label htmlFor="emailUpdates">Email Updates</label>
            <p className="setting-description">Receive email notifications for order status changes</p>
          </div>
          <div className="setting-control">
            <input
              type="checkbox"
              id="emailUpdates"
              checked={settings.emailUpdates}
              onChange={(e) => handleSettingChange('emailUpdates', e.target.checked)}
              data-testid="setting-email-updates"
            />
          </div>
        </div>

        <div className="setting-item">
          <div className="setting-info">
            <label htmlFor="darkMode">Dark Mode</label>
            <p className="setting-description">Use dark theme (follows system preference)</p>
          </div>
          <div className="setting-control">
            <input
              type="checkbox"
              id="darkMode"
              checked={settings.darkMode}
              onChange={(e) => handleSettingChange('darkMode', e.target.checked)}
              data-testid="setting-dark-mode"
            />
          </div>
        </div>
      </div>

      <div className="settings-section">
        <h3>System Information</h3>
        <div className="info-card">
          <p><strong>Application Version:</strong> 1.0.0</p>
          <p><strong>API Endpoint:</strong> http://localhost:8000</p>
          <p><strong>Environment:</strong> Development</p>
        </div>
      </div>

      <div className="settings-section">
        <h3>Actions</h3>
        <div className="actions-grid">
          <button className="action-btn" data-testid="export-data-btn">
            Export Data
          </button>
          <button className="action-btn" data-testid="clear-cache-btn">
            Clear Cache
          </button>
          <button className="action-btn danger" data-testid="reset-settings-btn">
            Reset Settings
          </button>
        </div>
      </div>
    </div>
  )
}
