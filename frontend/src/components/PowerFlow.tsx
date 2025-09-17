import React from 'react';
import { Box, Paper, Typography, Grid } from '@mui/material';
import { 
  BatteryChargingFull, 
  Home, 
  ElectricBolt,
  ArrowForward,
  ArrowBack
} from '@mui/icons-material';

interface PowerFlowProps {
  gridPower: number;
  batteryPower: number;
  solarPower: number;
  homePower: number;
}

const PowerFlow: React.FC<PowerFlowProps> = ({
  gridPower,
  batteryPower,
  solarPower,
  homePower,
}) => {
  const formatPower = (value: number) => {
    const absValue = Math.abs(value);
    if (absValue >= 1000) {
      return `${(value / 1000).toFixed(2)} kW`;
    }
    return `${value.toFixed(0)} W`;
  };

  const getFlowDirection = (value: number) => {
    return value > 0 ? 'forward' : 'backward';
  };

  return (
    <Paper sx={{ p: 3, height: '100%' }}>
      <Typography variant="h6" gutterBottom>
        Power Flow
      </Typography>
      
      <Box sx={{ position: 'relative', height: 400, mt: 3 }}>
        {/* Grid */}
        <Box
          sx={{
            position: 'absolute',
            top: 50,
            left: '10%',
            textAlign: 'center',
          }}
        >
          <ElectricBolt sx={{ fontSize: 48, color: '#ff6b6b' }} />
          <Typography variant="h6">Grid</Typography>
          <Typography variant="body2" color={gridPower > 0 ? 'error' : 'success'}>
            {formatPower(gridPower)}
          </Typography>
        </Box>

        {/* Battery (F3800s) */}
        <Box
          sx={{
            position: 'absolute',
            top: 50,
            right: '10%',
            textAlign: 'center',
          }}
        >
          <BatteryChargingFull sx={{ fontSize: 48, color: '#00c896' }} />
          <Typography variant="h6">F3800 Battery</Typography>
          <Typography variant="body2" color={batteryPower > 0 ? 'success' : 'primary'}>
            {formatPower(batteryPower)}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            2 x 3.84 kWh
          </Typography>
        </Box>

        {/* Home */}
        <Box
          sx={{
            position: 'absolute',
            bottom: 50,
            left: '50%',
            transform: 'translateX(-50%)',
            textAlign: 'center',
          }}
        >
          <Home sx={{ fontSize: 48, color: '#00a0ff' }} />
          <Typography variant="h6">Home</Typography>
          <Typography variant="body2" color="primary">
            {formatPower(homePower)}
          </Typography>
        </Box>

        {/* Power Panel (Center) */}
        <Box
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 120,
            height: 120,
            borderRadius: '50%',
            backgroundColor: 'background.paper',
            border: 3,
            borderColor: 'primary.main',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: 3,
          }}
        >
          <Typography variant="body2" fontWeight="bold">
            Power Panel
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Smart Home
          </Typography>
        </Box>

        {/* Flow Lines */}
        {/* Grid to Panel */}
        <Box
          sx={{
            position: 'absolute',
            top: 110,
            left: '20%',
            width: '25%',
            height: 2,
            backgroundColor: gridPower !== 0 ? 'primary.main' : 'grey.300',
            '&::after': {
              content: '""',
              position: 'absolute',
              right: gridPower > 0 ? -8 : 'auto',
              left: gridPower < 0 ? -8 : 'auto',
              top: -7,
              width: 0,
              height: 0,
              borderStyle: 'solid',
              borderWidth: gridPower > 0 ? '8px 0 8px 16px' : '8px 16px 8px 0',
              borderColor: gridPower > 0 
                ? 'transparent transparent transparent primary.main'
                : 'transparent primary.main transparent transparent',
            },
          }}
        />

        {/* Battery to Panel */}
        <Box
          sx={{
            position: 'absolute',
            top: 110,
            right: '20%',
            width: '25%',
            height: 2,
            backgroundColor: batteryPower !== 0 ? 'primary.main' : 'grey.300',
            '&::after': {
              content: '""',
              position: 'absolute',
              left: batteryPower > 0 ? -8 : 'auto',
              right: batteryPower < 0 ? -8 : 'auto',
              top: -7,
              width: 0,
              height: 0,
              borderStyle: 'solid',
              borderWidth: batteryPower > 0 ? '8px 16px 8px 0' : '8px 0 8px 16px',
              borderColor: batteryPower > 0 
                ? 'transparent primary.main transparent transparent'
                : 'transparent transparent transparent primary.main',
            },
          }}
        />

        {/* Panel to Home */}
        <Box
          sx={{
            position: 'absolute',
            bottom: 110,
            left: '50%',
            transform: 'translateX(-50%)',
            width: 2,
            height: '25%',
            backgroundColor: homePower !== 0 ? 'primary.main' : 'grey.300',
            '&::after': {
              content: '""',
              position: 'absolute',
              bottom: -8,
              left: -7,
              width: 0,
              height: 0,
              borderStyle: 'solid',
              borderWidth: '16px 8px 0 8px',
              borderColor: 'primary.main transparent transparent transparent',
            },
          }}
        />

        {/* Flow Indicators */}
        <Box sx={{ position: 'absolute', bottom: 0, left: 0, right: 0 }}>
          <Grid container spacing={2}>
            <Grid item xs={4}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="caption" color="text.secondary">
                  {gridPower > 0 ? 'Importing' : gridPower < 0 ? 'Exporting' : 'No Grid Flow'}
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={4}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="caption" color="text.secondary">
                  {batteryPower > 0 ? 'Charging' : batteryPower < 0 ? 'Discharging' : 'Battery Idle'}
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={4}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="caption" color="text.secondary">
                  Home Load
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </Box>
      </Box>
    </Paper>
  );
};

export default PowerFlow;
