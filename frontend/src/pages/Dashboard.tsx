import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  AppBar,
  Toolbar,
  IconButton,
  Button,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  SelectChangeEvent,
  Alert,
  Snackbar,
} from '@mui/material';
import {
  Logout as LogoutIcon,
  History as HistoryIcon,
  BatteryChargingFull,
  SolarPower,
  Home,
  PowerSettingsNew,
  Sync as SyncIcon,
  DeviceHub as DeviceHubIcon,
  AccountBalanceWallet,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { format } from 'date-fns';

import { useAuth } from '../contexts/AuthContext';
import { energyApi, wsService } from '../services/api';
import { EnergyData, Device } from '../types';
import PowerFlow from '../components/PowerFlow';

const COLORS = ['#00a0ff', '#ff6b6b', '#00c896', '#ffd93d'];

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [realtimeData, setRealtimeData] = useState<EnergyData[]>([]);
  const [historicalData, setHistoricalData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDevice, setSelectedDevice] = useState<string>('all');
  const [syncing, setSyncing] = useState(false);
  const [syncMessage, setSyncMessage] = useState<{type: 'success' | 'error', text: string} | null>(null);

  useEffect(() => {
    fetchData();
    
    // Set up WebSocket listeners
    wsService.on('data_update', handleDataUpdate);
    
    // Refresh data every 30 seconds
    const interval = setInterval(fetchData, 30000);
    
    return () => {
      wsService.off('data_update', handleDataUpdate);
      clearInterval(interval);
    };
  }, [selectedDevice]);

  const fetchData = async () => {
    try {
      const deviceId = selectedDevice === 'all' ? undefined : parseInt(selectedDevice);
      
      // Fetch realtime data
      const realtime = await energyApi.getRealtimeData(deviceId);
      setRealtimeData(Array.isArray(realtime) ? realtime : [realtime]);
      
      // Fetch historical data for the last 24 hours
      const endDate = new Date();
      const startDate = new Date(endDate.getTime() - 24 * 60 * 60 * 1000);
      
      const historical = await energyApi.getHistoricalData({
        device_id: deviceId,
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString(),
        interval: 'hour',
      });
      
      setHistoricalData(historical);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
      setLoading(false);
    }
  };

  const handleDataUpdate = (data: any) => {
    // Handle WebSocket data updates
    if (data.data) {
      // Update power flow data if available
      if (data.data.power_flow) {
        const flow = data.data.power_flow;
        setRealtimeData(prev => [{
          timestamp: new Date().toISOString(),
          grid_power: flow.grid,
          battery_power: flow.battery,
          solar_power: flow.solar,
          home_power: flow.home,
          battery_soc: flow.battery_soc || 0,
          grid_energy_imported: data.data.totals?.system_savings || 0,
          grid_energy_exported: 0,
          battery_energy_charged: 0,
          battery_energy_discharged: 0,
          solar_energy_generated: data.data.totals?.total_generation || 0,
          home_energy_consumed: 0,
        }]);
      }
    }
  };

  const handleDeviceChange = (event: SelectChangeEvent) => {
    setSelectedDevice(event.target.value);
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleSyncNow = async () => {
    setSyncing(true);
    setSyncMessage(null);
    
    try {
      await energyApi.syncNow();
      setSyncMessage({ type: 'success', text: 'Data sync initiated successfully! Data will be updated shortly.' });
      // Refresh data after a short delay
      setTimeout(() => {
        fetchData();
      }, 3000);
    } catch (error) {
      console.error('Error syncing data:', error);
      setSyncMessage({ type: 'error', text: 'Failed to sync data. Please try again.' });
    } finally {
      setSyncing(false);
    }
  };

  const calculateTotals = () => {
    if (realtimeData.length === 0) return null;
    
    const totals = realtimeData.reduce((acc, data) => ({
      gridPower: acc.gridPower + (data.grid_power || 0),
      batteryPower: acc.batteryPower + (data.battery_power || 0),
      solarPower: acc.solarPower + (data.solar_power || 0),
      homePower: acc.homePower + (data.home_power || 0),
      batterySoc: data.battery_soc || acc.batterySoc,
      systemSavings: data.grid_energy_imported || acc.systemSavings,
      carbonSaved: 0, // Will be updated from API
    }), {
      gridPower: 0,
      batteryPower: 0,
      solarPower: 0,
      homePower: 0,
      batterySoc: 0,
      systemSavings: 0,
      carbonSaved: 0,
    });
    
    return totals;
  };

  const formatPower = (value: number | null) => {
    if (value === null) return '0 W';
    const absValue = Math.abs(value);
    if (absValue >= 1000) {
      return `${(value / 1000).toFixed(2)} kW`;
    }
    return `${value.toFixed(0)} W`;
  };

  const totals = calculateTotals();

  const pieData = totals ? [
    { name: 'Solar', value: Math.abs(totals.solarPower) },
    { name: 'Battery', value: totals.batteryPower > 0 ? totals.batteryPower : 0 },
    { name: 'Grid', value: totals.gridPower > 0 ? totals.gridPower : 0 },
  ].filter(item => item.value > 0) : [];

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Anker Solix Monitor - {user?.username}
          </Typography>
          
          {user?.devices && user.devices.length > 1 && (
            <FormControl sx={{ m: 1, minWidth: 200 }} size="small">
              <InputLabel id="device-select-label">Device</InputLabel>
              <Select
                labelId="device-select-label"
                id="device-select"
                value={selectedDevice}
                label="Device"
                onChange={handleDeviceChange}
              >
                <MenuItem value="all">All Devices</MenuItem>
                {user.devices.map((device) => (
                  <MenuItem key={device.id} value={device.id.toString()}>
                    {device.device_name} ({device.device_type})
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          )}
          
          <Button
            color="inherit"
            startIcon={syncing ? <CircularProgress size={20} color="inherit" /> : <SyncIcon />}
            onClick={handleSyncNow}
            disabled={syncing}
            sx={{ mr: 2 }}
          >
            {syncing ? 'Syncing...' : 'Sync Now'}
          </Button>
          
          <Button
            color="inherit"
            startIcon={<DeviceHubIcon />}
            onClick={() => navigate('/devices')}
            sx={{ mr: 2 }}
          >
            Devices
          </Button>
          
          <Button
            color="inherit"
            startIcon={<HistoryIcon />}
            onClick={() => navigate('/history')}
            sx={{ mr: 2 }}
          >
            History
          </Button>
          
          <IconButton
            size="large"
            edge="end"
            color="inherit"
            onClick={handleLogout}
          >
            <LogoutIcon />
          </IconButton>
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
        {loading ? (
          <Box display="flex" justifyContent="center" alignItems="center" minHeight="50vh">
            <CircularProgress />
          </Box>
        ) : (
          <Grid container spacing={3}>
            {/* Power Flow Cards */}
            <Grid item xs={12} md={3}>
              <Paper
                sx={{
                  p: 2,
                  display: 'flex',
                  flexDirection: 'column',
                  height: 140,
                  background: 'linear-gradient(45deg, #2196F3 30%, #21CBF3 90%)',
                }}
              >
                <Box display="flex" alignItems="center" mb={1}>
                  <PowerSettingsNew sx={{ mr: 1 }} />
                  <Typography component="h2" variant="h6">
                    Grid Power
                  </Typography>
                </Box>
                <Typography component="p" variant="h4" sx={{ flexGrow: 1 }}>
                  {formatPower(totals?.gridPower || 0)}
                </Typography>
                <Typography color="text.secondary" sx={{ fontSize: 14 }}>
                  {(totals?.gridPower || 0) > 0 ? 'Drawing from grid' : 'Feeding to grid'}
                </Typography>
              </Paper>
            </Grid>

            <Grid item xs={12} md={3}>
              <Paper
                sx={{
                  p: 2,
                  display: 'flex',
                  flexDirection: 'column',
                  height: 140,
                  background: 'linear-gradient(45deg, #00c896 30%, #00e5a0 90%)',
                }}
              >
                <Box display="flex" alignItems="center" mb={1}>
                  <BatteryChargingFull sx={{ mr: 1 }} />
                  <Typography component="h2" variant="h6">
                    Battery
                  </Typography>
                </Box>
                <Typography component="p" variant="h4" sx={{ flexGrow: 1 }}>
                  {formatPower(totals?.batteryPower || 0)}
                </Typography>
                <Typography color="text.secondary" sx={{ fontSize: 14 }}>
                  {(totals?.batterySoc || 0) > 0 ? `${totals?.batterySoc || 0}% charged` : 
                   (totals?.batteryPower || 0) > 0 ? 'Charging' : 
                   (totals?.batteryPower || 0) < 0 ? 'Discharging' : 'Idle'}
                </Typography>
              </Paper>
            </Grid>

            <Grid item xs={12} md={3}>
              <Paper
                sx={{
                  p: 2,
                  display: 'flex',
                  flexDirection: 'column',
                  height: 140,
                  background: 'linear-gradient(45deg, #4CAF50 30%, #66BB6A 90%)',
                }}
              >
                <Box display="flex" alignItems="center" mb={1}>
                  <AccountBalanceWallet sx={{ mr: 1 }} />
                  <Typography component="h2" variant="h6">
                    System Savings
                  </Typography>
                </Box>
                <Typography component="p" variant="h4" sx={{ flexGrow: 1 }}>
                  ${totals?.systemSavings || 0}
                </Typography>
                <Typography color="text.secondary" sx={{ fontSize: 14 }}>
                  {totals?.carbonSaved || 0} kg CO₂ saved
                </Typography>
              </Paper>
            </Grid>

            <Grid item xs={12} md={3}>
              <Paper
                sx={{
                  p: 2,
                  display: 'flex',
                  flexDirection: 'column',
                  height: 140,
                  background: 'linear-gradient(45deg, #ff6b6b 30%, #ff8787 90%)',
                }}
              >
                <Box display="flex" alignItems="center" mb={1}>
                  <Home sx={{ mr: 1 }} />
                  <Typography component="h2" variant="h6">
                    Home Usage
                  </Typography>
                </Box>
                <Typography component="p" variant="h4" sx={{ flexGrow: 1 }}>
                  {formatPower(totals?.homePower || 0)}
                </Typography>
                <Typography color="text.secondary" sx={{ fontSize: 14 }}>
                  Consuming
                </Typography>
              </Paper>
            </Grid>

            {/* Power Flow Visualization */}
            <Grid item xs={12}>
              <PowerFlow
                gridPower={totals?.gridPower || 0}
                batteryPower={totals?.batteryPower || 0}
                solarPower={totals?.solarPower || 0}
                homePower={totals?.homePower || 0}
              />
            </Grid>

            {/* Power Distribution Pie Chart */}
            <Grid item xs={12} md={4}>
              <Paper sx={{ p: 2, height: 400 }}>
                <Typography component="h2" variant="h6" gutterBottom>
                  Power Sources
                </Typography>
                <ResponsiveContainer width="100%" height="90%">
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      outerRadius={120}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value: number) => formatPower(value)} />
                  </PieChart>
                </ResponsiveContainer>
              </Paper>
            </Grid>

            {/* 24-Hour Power Trend */}
            <Grid item xs={12} md={8}>
              <Paper sx={{ p: 2, height: 400 }}>
                <Typography component="h2" variant="h6" gutterBottom>
                  24-Hour Power Trend
                </Typography>
                <ResponsiveContainer width="100%" height="90%">
                  <LineChart
                    data={historicalData}
                    margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={(value) => format(new Date(value), 'HH:mm')}
                    />
                    <YAxis tickFormatter={(value) => `${(value / 1000).toFixed(1)}kW`} />
                    <Tooltip
                      labelFormatter={(value) => format(new Date(value), 'MMM dd, HH:mm')}
                      formatter={(value: number) => formatPower(value)}
                    />
                    <Legend />
                    <Line
                      type="monotone"
                      dataKey="grid_power"
                      stroke="#2196F3"
                      name="Grid"
                      strokeWidth={2}
                    />
                    <Line
                      type="monotone"
                      dataKey="battery_power"
                      stroke="#00c896"
                      name="Battery"
                      strokeWidth={2}
                    />
                    <Line
                      type="monotone"
                      dataKey="solar_power"
                      stroke="#ffd93d"
                      name="Solar"
                      strokeWidth={2}
                    />
                    <Line
                      type="monotone"
                      dataKey="home_power"
                      stroke="#ff6b6b"
                      name="Home"
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </Paper>
            </Grid>

            {/* Battery State of Charge */}
            <Grid item xs={12}>
              <Paper sx={{ p: 2, height: 300 }}>
                <Typography component="h2" variant="h6" gutterBottom>
                  Battery State of Charge
                </Typography>
                <ResponsiveContainer width="100%" height="90%">
                  <AreaChart
                    data={historicalData}
                    margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={(value) => format(new Date(value), 'HH:mm')}
                    />
                    <YAxis domain={[0, 100]} tickFormatter={(value) => `${value}%`} />
                    <Tooltip
                      labelFormatter={(value) => format(new Date(value), 'MMM dd, HH:mm')}
                      formatter={(value: number) => `${value}%`}
                    />
                    <Area
                      type="monotone"
                      dataKey="battery_soc"
                      stroke="#00c896"
                      fill="#00c896"
                      fillOpacity={0.6}
                      name="Battery %"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </Paper>
            </Grid>
          </Grid>
        )}
      </Container>
      
      <Snackbar
        open={syncMessage !== null}
        autoHideDuration={6000}
        onClose={() => setSyncMessage(null)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert
          onClose={() => setSyncMessage(null)}
          severity={syncMessage?.type}
          sx={{ width: '100%' }}
        >
          {syncMessage?.text}
        </Alert>
      </Snackbar>
    </>
  );
};

export default Dashboard;
