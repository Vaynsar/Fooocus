import React, { useState } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { 
  User, 
  Volume2, 
  Monitor, 
  Shield, 
  Home, 
  Brain,
  Save,
  RotateCcw,
  Download,
  Upload
} from 'lucide-react';

const Container = styled.div`
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
  padding: 20px;
  overflow-y: auto;
`;

const Header = styled.div`
  text-align: center;
  margin-bottom: 40px;
`;

const Title = styled.h1`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 2.5rem;
  color: ${props => props.theme.colors.primary};
  text-shadow: ${props => props.theme.effects.glow};
  margin-bottom: 10px;
`;

const Subtitle = styled.p`
  font-size: 1.2rem;
  color: ${props => props.theme.colors.textSecondary};
  margin: 0;
`;

const SettingsGrid = styled.div`
  display: grid;
  grid-template-columns: 250px 1fr;
  gap: 30px;
  max-width: 1200px;
  margin: 0 auto;
`;

const Sidebar = styled.div`
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 20px;
  height: fit-content;
  backdrop-filter: blur(10px);
`;

const SidebarItem = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  margin-bottom: 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: ${props => props.active ? 'rgba(0, 255, 255, 0.2)' : 'transparent'};
  border: 1px solid ${props => props.active ? props.theme.colors.primary : 'transparent'};
  
  &:hover {
    background: rgba(0, 255, 255, 0.1);
  }
  
  .icon {
    color: ${props => props.active ? props.theme.colors.primary : props.theme.colors.textSecondary};
  }
  
  .text {
    color: ${props => props.active ? props.theme.colors.text : props.theme.colors.textSecondary};
    font-family: ${props => props.theme.fonts.primary};
    font-size: 0.9rem;
  }
`;

const Content = styled.div`
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 30px;
  backdrop-filter: blur(10px);
`;

const SectionTitle = styled.h2`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 1.8rem;
  color: ${props => props.theme.colors.primary};
  margin-bottom: 20px;
`;

const SettingGroup = styled.div`
  margin-bottom: 30px;
`;

const SettingItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding: 15px;
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 8px;
  
  .label {
    color: ${props => props.theme.colors.text};
    font-size: 1rem;
    font-weight: 500;
  }
  
  .description {
    color: ${props => props.theme.colors.textSecondary};
    font-size: 0.8rem;
    margin-top: 4px;
  }
`;

const Input = styled.input`
  background: rgba(0, 255, 255, 0.1);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 6px;
  color: ${props => props.theme.colors.text};
  padding: 8px 12px;
  font-size: 0.9rem;
  outline: none;
  min-width: 200px;
  
  &:focus {
    box-shadow: ${props => props.theme.effects.glow};
  }
`;

const Select = styled.select`
  background: rgba(0, 255, 255, 0.1);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 6px;
  color: ${props => props.theme.colors.text};
  padding: 8px 12px;
  font-size: 0.9rem;
  outline: none;
  min-width: 200px;
  
  &:focus {
    box-shadow: ${props => props.theme.effects.glow};
  }
`;

const Slider = styled.input`
  width: 200px;
  height: 6px;
  border-radius: 3px;
  background: rgba(0, 255, 255, 0.2);
  outline: none;
  -webkit-appearance: none;
  
  &::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: ${props => props.theme.colors.primary};
    cursor: pointer;
  }
  
  &::-moz-range-thumb {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: ${props => props.theme.colors.primary};
    cursor: pointer;
    border: none;
  }
`;

const Toggle = styled.button`
  width: 50px;
  height: 25px;
  border-radius: 25px;
  border: none;
  background: ${props => props.active ? props.theme.colors.primary : 'rgba(0, 255, 255, 0.2)'};
  position: relative;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &::after {
    content: '';
    position: absolute;
    top: 2px;
    left: ${props => props.active ? '27px' : '2px'};
    width: 21px;
    height: 21px;
    border-radius: 50%;
    background: white;
    transition: all 0.3s ease;
  }
`;

const Button = styled(motion.button)`
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: ${props => props.primary ? props.theme.colors.primary : 'rgba(0, 255, 255, 0.1)'};
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 25px;
  color: ${props => props.primary ? props.theme.colors.background : props.theme.colors.primary};
  cursor: pointer;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
  font-family: ${props => props.theme.fonts.primary};
  font-weight: 700;
  
  &:hover {
    background: ${props => props.primary ? props.theme.colors.secondary : props.theme.colors.primary}30;
    box-shadow: ${props => props.theme.effects.glow};
  }
  
  svg {
    width: 20px;
    height: 20px;
  }
`;

const ButtonGroup = styled.div`
  display: flex;
  gap: 15px;
  margin-top: 30px;
  justify-content: flex-end;
`;

const Settings = () => {
  const [activeSection, setActiveSection] = useState('general');
  const [settings, setSettings] = useState({
    general: {
      name: 'Suryansh',
      language: 'en-US',
      timezone: 'UTC',
      theme: 'dark'
    },
    voice: {
      enabled: true,
      wakeWord: 'VAYNSAR',
      language: 'en-US',
      voice: 'default',
      volume: 0.8,
      speed: 1.0
    },
    display: {
      brightness: 80,
      contrast: 50,
      holographic: true,
      animations: true
    },
    security: {
      cameras: true,
      motionDetection: true,
      faceRecognition: true,
      alerts: true
    },
    smartHome: {
      autoMode: false,
      energySaving: true,
      scenes: true,
      notifications: true
    },
    ai: {
      personality: 'professional',
      responseLength: 'medium',
      learning: true,
      context: true
    }
  });
  
  const sections = [
    { id: 'general', label: 'General', icon: User },
    { id: 'voice', label: 'Voice', icon: Volume2 },
    { id: 'display', label: 'Display', icon: Monitor },
    { id: 'security', label: 'Security', icon: Shield },
    { id: 'smartHome', label: 'Smart Home', icon: Home },
    { id: 'ai', label: 'AI Settings', icon: Brain }
  ];
  
  const updateSetting = (section, key, value) => {
    setSettings(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [key]: value
      }
    }));
  };
  
  const handleSave = () => {
    // Save settings to backend
    console.log('Saving settings:', settings);
    // Show success message
  };
  
  const handleReset = () => {
    // Reset to default settings
    console.log('Resetting settings');
  };
  
  const handleExport = () => {
    // Export settings
    const dataStr = JSON.stringify(settings, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'vaynsar-settings.json';
    link.click();
  };
  
  const handleImport = () => {
    // Import settings
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = (e) => {
      const file = e.target.files[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
          try {
            const importedSettings = JSON.parse(e.target.result);
            setSettings(importedSettings);
          } catch (error) {
            console.error('Error importing settings:', error);
          }
        };
        reader.readAsText(file);
      }
    };
    input.click();
  };
  
  const renderGeneralSettings = () => (
    <SettingGroup>
      <SettingItem>
        <div>
          <div className="label">Name</div>
          <div className="description">Your name for personalized interactions</div>
        </div>
        <Input
          value={settings.general.name}
          onChange={(e) => updateSetting('general', 'name', e.target.value)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Language</div>
          <div className="description">Primary language for VAYNSAR</div>
        </div>
        <Select
          value={settings.general.language}
          onChange={(e) => updateSetting('general', 'language', e.target.value)}
        >
          <option value="en-US">English (US)</option>
          <option value="en-GB">English (UK)</option>
          <option value="es-ES">Spanish</option>
          <option value="fr-FR">French</option>
          <option value="de-DE">German</option>
        </Select>
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Timezone</div>
          <div className="description">Your local timezone</div>
        </div>
        <Select
          value={settings.general.timezone}
          onChange={(e) => updateSetting('general', 'timezone', e.target.value)}
        >
          <option value="UTC">UTC</option>
          <option value="America/New_York">Eastern Time</option>
          <option value="America/Chicago">Central Time</option>
          <option value="America/Denver">Mountain Time</option>
          <option value="America/Los_Angeles">Pacific Time</option>
        </Select>
      </SettingItem>
    </SettingGroup>
  );
  
  const renderVoiceSettings = () => (
    <SettingGroup>
      <SettingItem>
        <div>
          <div className="label">Voice Recognition</div>
          <div className="description">Enable voice commands</div>
        </div>
        <Toggle
          active={settings.voice.enabled}
          onClick={() => updateSetting('voice', 'enabled', !settings.voice.enabled)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Wake Word</div>
          <div className="description">Word to activate VAYNSAR</div>
        </div>
        <Input
          value={settings.voice.wakeWord}
          onChange={(e) => updateSetting('voice', 'wakeWord', e.target.value)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Voice Volume</div>
          <div className="description">Volume level for responses</div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Slider
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={settings.voice.volume}
            onChange={(e) => updateSetting('voice', 'volume', parseFloat(e.target.value))}
          />
          <span>{Math.round(settings.voice.volume * 100)}%</span>
        </div>
      </SettingItem>
    </SettingGroup>
  );
  
  const renderDisplaySettings = () => (
    <SettingGroup>
      <SettingItem>
        <div>
          <div className="label">Brightness</div>
          <div className="description">Screen brightness level</div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Slider
            type="range"
            min="0"
            max="100"
            value={settings.display.brightness}
            onChange={(e) => updateSetting('display', 'brightness', parseInt(e.target.value))}
          />
          <span>{settings.display.brightness}%</span>
        </div>
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Holographic Effects</div>
          <div className="description">Enable 3D holographic UI</div>
        </div>
        <Toggle
          active={settings.display.holographic}
          onClick={() => updateSetting('display', 'holographic', !settings.display.holographic)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Animations</div>
          <div className="description">Enable smooth animations</div>
        </div>
        <Toggle
          active={settings.display.animations}
          onClick={() => updateSetting('display', 'animations', !settings.display.animations)}
        />
      </SettingItem>
    </SettingGroup>
  );
  
  const renderSecuritySettings = () => (
    <SettingGroup>
      <SettingItem>
        <div>
          <div className="label">Security Cameras</div>
          <div className="description">Enable camera monitoring</div>
        </div>
        <Toggle
          active={settings.security.cameras}
          onClick={() => updateSetting('security', 'cameras', !settings.security.cameras)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Motion Detection</div>
          <div className="description">Detect motion in camera feeds</div>
        </div>
        <Toggle
          active={settings.security.motionDetection}
          onClick={() => updateSetting('security', 'motionDetection', !settings.security.motionDetection)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Face Recognition</div>
          <div className="description">Recognize faces in camera feeds</div>
        </div>
        <Toggle
          active={settings.security.faceRecognition}
          onClick={() => updateSetting('security', 'faceRecognition', !settings.security.faceRecognition)}
        />
      </SettingItem>
    </SettingGroup>
  );
  
  const renderSmartHomeSettings = () => (
    <SettingGroup>
      <SettingItem>
        <div>
          <div className="label">Auto Mode</div>
          <div className="description">Automatically control devices based on patterns</div>
        </div>
        <Toggle
          active={settings.smartHome.autoMode}
          onClick={() => updateSetting('smartHome', 'autoMode', !settings.smartHome.autoMode)}
        />
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Energy Saving</div>
          <div className="description">Optimize energy usage</div>
        </div>
        <Toggle
          active={settings.smartHome.energySaving}
          onClick={() => updateSetting('smartHome', 'energySaving', !settings.smartHome.energySaving)}
        />
      </SettingItem>
    </SettingGroup>
  );
  
  const renderAISettings = () => (
    <SettingGroup>
      <SettingItem>
        <div>
          <div className="label">Personality</div>
          <div className="description">VAYNSAR's communication style</div>
        </div>
        <Select
          value={settings.ai.personality}
          onChange={(e) => updateSetting('ai', 'personality', e.target.value)}
        >
          <option value="professional">Professional</option>
          <option value="friendly">Friendly</option>
          <option value="casual">Casual</option>
          <option value="technical">Technical</option>
        </Select>
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Response Length</div>
          <div className="description">Length of AI responses</div>
        </div>
        <Select
          value={settings.ai.responseLength}
          onChange={(e) => updateSetting('ai', 'responseLength', e.target.value)}
        >
          <option value="short">Short</option>
          <option value="medium">Medium</option>
          <option value="long">Long</option>
        </Select>
      </SettingItem>
      
      <SettingItem>
        <div>
          <div className="label">Learning Mode</div>
          <div className="description">Learn from interactions</div>
        </div>
        <Toggle
          active={settings.ai.learning}
          onClick={() => updateSetting('ai', 'learning', !settings.ai.learning)}
        />
      </SettingItem>
    </SettingGroup>
  );
  
  const renderContent = () => {
    switch (activeSection) {
      case 'general': return renderGeneralSettings();
      case 'voice': return renderVoiceSettings();
      case 'display': return renderDisplaySettings();
      case 'security': return renderSecuritySettings();
      case 'smartHome': return renderSmartHomeSettings();
      case 'ai': return renderAISettings();
      default: return renderGeneralSettings();
    }
  };
  
  return (
    <Container>
      <Header>
        <Title>Settings</Title>
        <Subtitle>Configure VAYNSAR to your preferences</Subtitle>
      </Header>
      
      <SettingsGrid>
        <Sidebar>
          {sections.map((section) => (
            <SidebarItem
              key={section.id}
              active={activeSection === section.id}
              onClick={() => setActiveSection(section.id)}
            >
              <section.icon className="icon" size={20} />
              <span className="text">{section.label}</span>
            </SidebarItem>
          ))}
        </Sidebar>
        
        <Content>
          <SectionTitle>
            {sections.find(s => s.id === activeSection)?.label} Settings
          </SectionTitle>
          {renderContent()}
          
          <ButtonGroup>
            <Button onClick={handleImport} whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
              <Upload />
              Import
            </Button>
            <Button onClick={handleExport} whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
              <Download />
              Export
            </Button>
            <Button onClick={handleReset} whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
              <RotateCcw />
              Reset
            </Button>
            <Button primary onClick={handleSave} whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
              <Save />
              Save Changes
            </Button>
          </ButtonGroup>
        </Content>
      </SettingsGrid>
    </Container>
  );
};

export default Settings;