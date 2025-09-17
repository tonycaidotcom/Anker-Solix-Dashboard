import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  AppBar,
  Toolbar,
  IconButton,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  CircularProgress,
  Alert,
  Snackbar,
  Chip,
} from '@mui/material';
import {
  ArrowBack as ArrowBackIcon,
  Refresh as RefreshIcon,
  DeviceHub as DeviceHubIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { devicesApi } from '../services/api';

interface Device {
  id: number;
  device_id: string;
  device_name: string;
  device_type: string;
  device_model: string;
  serial_number: string;
  site_id: string;
  site_name: string;
  is_active: boolean;
}

const Devices: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [rediscovering, setRediscovering] = useState(false);
  const [message, setMessage] = useState<{type: 'success' | 'error', text: string} | null>(null);

  useEffect(() => {
    fetchDevices();
  }, []);

  const fetchDevices = async () => {
    try {
      const data = await devicesApi.getDevices();
      setDevices(data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching devices:', error);
      setMessage({ type: 'error', text: 'Failed to load devices' });
      setLoading(false);
    }
  };

  const handleRediscover = async () => {
    setRediscovering(true);
    try {
      const discoveredDevices = await devicesApi.rediscoverDevices();
      setMessage({ 
        type: 'success', 
        text: `Discovered ${discoveredDevices.length} devices! Refreshing list...` 
      });
      // Refresh the device list
      await fetchDevices();
    } catch (error) {
      console.error('Error rediscovering devices:', error);
      setMessage({ type: 'error', text: 'Failed to rediscover devices' });
    } finally {
      setRediscovering(false);
    }
  };

  const getDeviceTypeLabel = (type: string) => {
    const typeMap: { [key: string]: string } = {
      'pps': 'Power Station',
      'powerpanel': 'Power Panel',
      'smartmeter': 'Smart Meter',
      'solarbank': 'Solar Bank',
      'inverter': 'Inverter',
      'hes': 'Home Energy System',
    };
    return typeMap[type.toLowerCase()] || type;
  };

  const getDeviceTypeColor = (type: string): "default" | "primary" | "secondary" | "error" | "info" | "success" | "warning" => {
    const colorMap: { [key: string]: "default" | "primary" | "secondary" | "error" | "info" | "success" | "warning" } = {
      'pps': 'primary',
      'powerpanel': 'secondary',
      'smartmeter': 'info',
      'solarbank': 'success',
      'inverter': 'warning',
      'hes': 'error',
    };
    return colorMap[type.toLowerCase()] || 'default';
  };

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <IconButton
            size="large"
            edge="start"
            color="inherit"
            onClick={() => navigate('/dashboard')}
            sx={{ mr: 2 }}
          >
            <ArrowBackIcon />
          </IconButton>
          <DeviceHubIcon sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            My Devices - {user?.username}
          </Typography>
          <Button
            color="inherit"
            startIcon={rediscovering ? <CircularProgress size={20} color="inherit" /> : <RefreshIcon />}
            onClick={handleRediscover}
            disabled={rediscovering}
          >
            {rediscovering ? 'Discovering...' : 'Rediscover Devices'}
          </Button>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        {loading ? (
          <Box display="flex" justifyContent="center" alignItems="center" height={200}>
            <CircularProgress />
          </Box>
        ) : (
          <Paper sx={{ p: 3 }}>
            <Typography variant="h5" gutterBottom>
              Connected Devices
            </Typography>
            
            {devices.length === 0 ? (
              <Alert severity="info">
                No devices found. Click "Rediscover Devices" to search for your Anker devices.
              </Alert>
            ) : (
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Device Name</TableCell>
                      <TableCell>Type</TableCell>
                      <TableCell>Model</TableCell>
                      <TableCell>Serial Number</TableCell>
                      <TableCell>Site</TableCell>
                      <TableCell>Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {devices.map((device) => (
                      <TableRow key={device.id}>
                        <TableCell>
                          <Typography variant="body1" fontWeight="medium">
                            {device.device_name}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Chip 
                            label={getDeviceTypeLabel(device.device_type)} 
                            color={getDeviceTypeColor(device.device_type)}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{device.device_model}</TableCell>
                        <TableCell>
                          <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                            {device.serial_number}
                          </Typography>
                        </TableCell>
                        <TableCell>{device.site_name}</TableCell>
                        <TableCell>
                          <Chip 
                            label={device.is_active ? 'Active' : 'Inactive'} 
                            color={device.is_active ? 'success' : 'default'}
                            size="small"
                            variant="outlined"
                          />
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            )}

            <Box mt={3}>
              <Typography variant="body2" color="text.secondary">
                Expected devices: Smart Home Panel, 2x F3800 Units
              </Typography>
              {devices.length === 1 && devices[0].device_type === 'powerpanel' && (
                <Alert severity="info" sx={{ mt: 2 }}>
                  <Typography variant="body2" gutterBottom>
                    <strong>F3800 Units Not Detected</strong>
                  </Typography>
                  <Typography variant="caption" display="block">
                    Your F3800 units are not appearing in the device list. This could be because:
                  </Typography>
                  <ul style={{ margin: '8px 0', paddingLeft: '20px' }}>
                    <li><Typography variant="caption">They need to be connected and powered on</Typography></li>
                    <li><Typography variant="caption">They need to be paired with the Smart Home Panel in the Anker app</Typography></li>
                    <li><Typography variant="caption">The API may only show them when actively providing power</Typography></li>
                  </ul>
                  <Typography variant="caption">
                    Note: You can still view energy usage data even if the F3800 units don't appear as separate devices.
                  </Typography>
                </Alert>
              )}
              <Typography variant="caption" color="text.secondary">
                If your devices are not showing, try clicking "Rediscover Devices" to refresh the list from your Anker account.
              </Typography>
            </Box>
          </Paper>
        )}
      </Container>

      <Snackbar
        open={message !== null}
        autoHideDuration={6000}
        onClose={() => setMessage(null)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert
          onClose={() => setMessage(null)}
          severity={message?.type}
          sx={{ width: '100%' }}
        >
          {message?.text}
        </Alert>
      </Snackbar>
    </>
  );
};

export default Devices;
