export const theme = {
  colors: {
    primary: '#00ffff',
    secondary: '#0080ff',
    accent: '#ff6600',
    background: '#000011',
    surface: 'rgba(0, 20, 40, 0.8)',
    text: '#00ffff',
    textSecondary: '#80ccff',
    success: '#00ff00',
    warning: '#ffff00',
    error: '#ff0000',
    glass: 'rgba(0, 255, 255, 0.1)',
    glassBorder: 'rgba(0, 255, 255, 0.3)',
  },
  
  gradients: {
    primary: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)',
    secondary: 'linear-gradient(135deg, #0080ff 0%, #004080 100%)',
    accent: 'linear-gradient(135deg, #ff6600 0%, #cc3300 100%)',
    holographic: 'linear-gradient(45deg, rgba(0, 255, 255, 0.2) 0%, rgba(0, 128, 255, 0.2) 100%)',
  },
  
  shadows: {
    glow: '0 0 20px rgba(0, 255, 255, 0.5)',
    glowStrong: '0 0 30px rgba(0, 255, 255, 0.8)',
    panel: '0 8px 32px rgba(0, 0, 0, 0.3)',
    inset: 'inset 0 1px 0 rgba(255, 255, 255, 0.1)',
  },
  
  fonts: {
    primary: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
    mono: "'Courier New', Courier, monospace",
  },
  
  sizes: {
    borderRadius: '8px',
    borderRadiusLarge: '16px',
    spacing: {
      xs: '4px',
      sm: '8px',
      md: '16px',
      lg: '24px',
      xl: '32px',
      xxl: '48px',
    },
  },
  
  animations: {
    fadeIn: 'fadeIn 0.3s ease-in-out',
    slideUp: 'slideUp 0.4s ease-out',
    pulse: 'pulse 2s infinite',
    glow: 'glow 3s ease-in-out infinite alternate',
  },
  
  breakpoints: {
    mobile: '768px',
    tablet: '1024px',
    desktop: '1200px',
    wide: '1600px',
  },
  
  zIndex: {
    background: 1,
    content: 10,
    overlay: 100,
    modal: 1000,
    tooltip: 10000,
  },
};