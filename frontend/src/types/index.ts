export interface User {
  id: number;
  username: string;
  anker_email: string;
  anker_country: string;
  devices?: Device[];
}

export interface Device {
  id: number;
  device_id: string;
  device_name: string;
  device_type: string;
  device_model: string;
  site_name: string;
}

export interface EnergyData {
  timestamp: string;
  grid_power: number | null;
  battery_power: number | null;
  solar_power: number | null;
  home_power: number | null;
  battery_soc: number | null;
  grid_energy_imported?: number | null;
  grid_energy_exported?: number | null;
  battery_energy_charged?: number | null;
  battery_energy_discharged?: number | null;
  solar_energy_generated?: number | null;
  home_energy_consumed?: number | null;
}

export interface DailyStats {
  date: string;
  total_grid_imported: number | null;
  total_grid_exported: number | null;
  total_battery_charged: number | null;
  total_battery_discharged: number | null;
  total_solar_generated: number | null;
  total_home_consumed: number | null;
  peak_grid_power: number | null;
  peak_battery_power: number | null;
  peak_solar_power: number | null;
  peak_home_power: number | null;
  min_battery_soc: number | null;
  max_battery_soc: number | null;
  avg_battery_soc: number | null;
}

export interface MonthlyStats {
  month: string;
  year: number;
  total_grid_imported: number;
  total_grid_exported: number;
  total_battery_charged: number;
  total_battery_discharged: number;
  total_solar_generated: number;
  total_home_consumed: number;
  net_grid_usage: number;
  self_sufficiency_rate: number;
}
