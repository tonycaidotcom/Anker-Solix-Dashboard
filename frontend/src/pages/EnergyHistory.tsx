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
  ToggleButton,
  ToggleButtonGroup,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  SelectChangeEvent,
  Card,
  CardContent,
} from '@mui/material';
import {
  ArrowBack,
  CalendarMonth,
  CalendarToday,
} from '@mui/icons-material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { useNavigate } from 'react-router-dom';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts';
import { format, startOfMonth, endOfMonth, subDays } from 'date-fns';

import { useAuth } from '../contexts/AuthContext';
import { energyApi } from '../services/api';
import { DailyStats, MonthlyStats } from '../types';

const EnergyHistory: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [viewMode, setViewMode] = useState<'daily' | 'monthly'>('daily');
  const [dailyData, setDailyData] = useState<DailyStats[]>([]);
  const [monthlyData, setMonthlyData] = useState<MonthlyStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDevice, setSelectedDevice] = useState<string>('all');
  const [selectedDate, setSelectedDate] = useState<Date | null>(new Date());
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());

  useEffect(() => {
    if (viewMode === 'daily') {
      fetchDailyData();
    } else {
      fetchMonthlyData();
    }
  }, [viewMode, selectedDevice, selectedDate, selectedYear]);

  const fetchDailyData = async () => {
    setLoading(true);
    try {
      const deviceId = selectedDevice === 'all' ? undefined : parseInt(selectedDevice);
      
      let startDate, endDate;
      if (selectedDate) {
        startDate = startOfMonth(selectedDate);
        endDate = endOfMonth(selectedDate);
      } else {
        endDate = new Date();
        startDate = subDays(endDate, 30);
      }
      
      const data = await energyApi.getDailyStats({
        device_id: deviceId,
        start_date: format(startDate, 'yyyy-MM-dd'),
        end_date: format(endDate, 'yyyy-MM-dd'),
      });
      
      setDailyData(data);
    } catch (error) {
      console.error('Error fetching daily data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMonthlyData = async () => {
    setLoading(true);
    try {
      const deviceId = selectedDevice === 'all' ? undefined : parseInt(selectedDevice);
      
      const data = await energyApi.getMonthlyStats({
        device_id: deviceId,
        year: selectedYear,
      });
      
      setMonthlyData(data);
    } catch (error) {
      console.error('Error fetching monthly data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeviceChange = (event: SelectChangeEvent) => {
    setSelectedDevice(event.target.value);
  };

  const handleViewModeChange = (
    event: React.MouseEvent<HTMLElement>,
    newMode: 'daily' | 'monthly' | null,
  ) => {
    if (newMode !== null) {
      setViewMode(newMode);
    }
  };

  const calculateDailySummary = () => {
    if (dailyData.length === 0) return null;
    
    const totals = dailyData.reduce((acc, day) => ({
      gridImported: acc.gridImported + (day.total_grid_imported || 0),
      gridExported: acc.gridExported + (day.total_grid_exported || 0),
      solarGenerated: acc.solarGenerated + (day.total_solar_generated || 0),
      homeConsumed: acc.homeConsumed + (day.total_home_consumed || 0),
    }), {
      gridImported: 0,
      gridExported: 0,
      solarGenerated: 0,
      homeConsumed: 0,
    });
    
    const netGrid = totals.gridImported - totals.gridExported;
    const selfSufficiency = totals.homeConsumed > 0
      ? ((totals.homeConsumed - totals.gridImported) / totals.homeConsumed) * 100
      : 0;
    
    return {
      ...totals,
      netGrid,
      selfSufficiency: Math.max(0, Math.min(100, selfSufficiency)),
    };
  };

  const formatEnergy = (value: number | null) => {
    if (value === null) return '0 kWh';
    return `${value.toFixed(2)} kWh`;
  };

  const summary = calculateDailySummary();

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
            <ArrowBack />
          </IconButton>
          
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Energy History
          </Typography>
          
          <ToggleButtonGroup
            value={viewMode}
            exclusive
            onChange={handleViewModeChange}
            aria-label="view mode"
            sx={{ mr: 2 }}
          >
            <ToggleButton value="daily" aria-label="daily view">
              <CalendarToday sx={{ mr: 1 }} />
              Daily
            </ToggleButton>
            <ToggleButton value="monthly" aria-label="monthly view">
              <CalendarMonth sx={{ mr: 1 }} />
              Monthly
            </ToggleButton>
          </ToggleButtonGroup>
          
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
                    {device.device_name}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          )}
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
        {loading ? (
          <Box display="flex" justifyContent="center" alignItems="center" minHeight="50vh">
            <CircularProgress />
          </Box>
        ) : (
          <Grid container spacing={3}>
            {/* Date/Year Selector */}
            <Grid item xs={12}>
              <Paper sx={{ p: 2 }}>
                {viewMode === 'daily' ? (
                  <DatePicker
                    label="Select Month"
                    value={selectedDate}
                    onChange={(newValue) => setSelectedDate(newValue)}
                    views={['year', 'month']}
                    openTo="month"
                  />
                ) : (
                  <FormControl sx={{ minWidth: 200 }}>
                    <InputLabel id="year-select-label">Year</InputLabel>
                    <Select
                      labelId="year-select-label"
                      id="year-select"
                      value={selectedYear}
                      label="Year"
                      onChange={(e) => setSelectedYear(Number(e.target.value))}
                    >
                      {[2024, 2025, 2026].map((year) => (
                        <MenuItem key={year} value={year}>
                          {year}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                )}
              </Paper>
            </Grid>

            {/* Summary Cards - Daily View */}
            {viewMode === 'daily' && summary && (
              <>
                <Grid item xs={12} md={3}>
                  <Card>
                    <CardContent>
                      <Typography color="text.secondary" gutterBottom>
                        Total Solar Generated
                      </Typography>
                      <Typography variant="h5" component="div">
                        {formatEnergy(summary.solarGenerated)}
                      </Typography>
                    </CardContent>
                  </Card>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Card>
                    <CardContent>
                      <Typography color="text.secondary" gutterBottom>
                        Net Grid Usage
                      </Typography>
                      <Typography variant="h5" component="div" color={summary.netGrid > 0 ? 'error' : 'success'}>
                        {formatEnergy(summary.netGrid)}
                      </Typography>
                    </CardContent>
                  </Card>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Card>
                    <CardContent>
                      <Typography color="text.secondary" gutterBottom>
                        Home Consumption
                      </Typography>
                      <Typography variant="h5" component="div">
                        {formatEnergy(summary.homeConsumed)}
                      </Typography>
                    </CardContent>
                  </Card>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Card>
                    <CardContent>
                      <Typography color="text.secondary" gutterBottom>
                        Self Sufficiency
                      </Typography>
                      <Typography variant="h5" component="div" color="primary">
                        {summary.selfSufficiency.toFixed(1)}%
                      </Typography>
                    </CardContent>
                  </Card>
                </Grid>
              </>
            )}

            {/* Daily Energy Chart */}
            {viewMode === 'daily' && (
              <Grid item xs={12}>
                <Paper sx={{ p: 2, height: 500 }}>
                  <Typography component="h2" variant="h6" gutterBottom>
                    Daily Energy Production & Consumption
                  </Typography>
                  <ResponsiveContainer width="100%" height="90%">
                    <BarChart
                      data={dailyData}
                      margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis
                        dataKey="date"
                        tickFormatter={(value) => format(new Date(value), 'MMM dd')}
                      />
                      <YAxis tickFormatter={(value) => `${value} kWh`} />
                      <Tooltip
                        labelFormatter={(value) => format(new Date(value), 'MMM dd, yyyy')}
                        formatter={(value: number) => formatEnergy(value)}
                      />
                      <Legend />
                      <Bar dataKey="total_solar_generated" fill="#ffd93d" name="Solar Generated" />
                      <Bar dataKey="total_home_consumed" fill="#ff6b6b" name="Home Consumed" />
                      <Bar dataKey="total_grid_imported" fill="#2196F3" name="Grid Imported" />
                      <Bar dataKey="total_grid_exported" fill="#00c896" name="Grid Exported" />
                    </BarChart>
                  </ResponsiveContainer>
                </Paper>
              </Grid>
            )}

            {/* Monthly Energy Chart */}
            {viewMode === 'monthly' && (
              <>
                <Grid item xs={12} lg={8}>
                  <Paper sx={{ p: 2, height: 500 }}>
                    <Typography component="h2" variant="h6" gutterBottom>
                      Monthly Energy Overview
                    </Typography>
                    <ResponsiveContainer width="100%" height="90%">
                      <LineChart
                        data={monthlyData}
                        margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="month" />
                        <YAxis tickFormatter={(value) => `${value} kWh`} />
                        <Tooltip formatter={(value: number) => formatEnergy(value)} />
                        <Legend />
                        <Line
                          type="monotone"
                          dataKey="total_solar_generated"
                          stroke="#ffd93d"
                          strokeWidth={3}
                          name="Solar Generated"
                        />
                        <Line
                          type="monotone"
                          dataKey="total_home_consumed"
                          stroke="#ff6b6b"
                          strokeWidth={3}
                          name="Home Consumed"
                        />
                        <Line
                          type="monotone"
                          dataKey="net_grid_usage"
                          stroke="#2196F3"
                          strokeWidth={3}
                          name="Net Grid Usage"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </Paper>
                </Grid>

                <Grid item xs={12} lg={4}>
                  <Paper sx={{ p: 2, height: 500 }}>
                    <Typography component="h2" variant="h6" gutterBottom>
                      Self Sufficiency Rate
                    </Typography>
                    <ResponsiveContainer width="100%" height="90%">
                      <RadarChart data={monthlyData}>
                        <PolarGrid />
                        <PolarAngleAxis dataKey="month" />
                        <PolarRadiusAxis angle={90} domain={[0, 100]} />
                        <Radar
                          name="Self Sufficiency %"
                          dataKey="self_sufficiency_rate"
                          stroke="#00c896"
                          fill="#00c896"
                          fillOpacity={0.6}
                        />
                        <Tooltip formatter={(value: number) => `${value.toFixed(1)}%`} />
                      </RadarChart>
                    </ResponsiveContainer>
                  </Paper>
                </Grid>
              </>
            )}

            {/* Battery Statistics - Daily View */}
            {viewMode === 'daily' && (
              <Grid item xs={12}>
                <Paper sx={{ p: 2, height: 400 }}>
                  <Typography component="h2" variant="h6" gutterBottom>
                    Battery State of Charge Range
                  </Typography>
                  <ResponsiveContainer width="100%" height="90%">
                    <LineChart
                      data={dailyData}
                      margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis
                        dataKey="date"
                        tickFormatter={(value) => format(new Date(value), 'MMM dd')}
                      />
                      <YAxis domain={[0, 100]} tickFormatter={(value) => `${value}%`} />
                      <Tooltip
                        labelFormatter={(value) => format(new Date(value), 'MMM dd, yyyy')}
                        formatter={(value: number) => `${value}%`}
                      />
                      <Legend />
                      <Line
                        type="monotone"
                        dataKey="max_battery_soc"
                        stroke="#00c896"
                        strokeWidth={2}
                        name="Max SoC"
                      />
                      <Line
                        type="monotone"
                        dataKey="avg_battery_soc"
                        stroke="#00a0ff"
                        strokeWidth={2}
                        strokeDasharray="5 5"
                        name="Avg SoC"
                      />
                      <Line
                        type="monotone"
                        dataKey="min_battery_soc"
                        stroke="#ff6b6b"
                        strokeWidth={2}
                        name="Min SoC"
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </Paper>
              </Grid>
            )}
          </Grid>
        )}
      </Container>
    </>
  );
};

export default EnergyHistory;
