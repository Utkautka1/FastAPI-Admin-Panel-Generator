import React, { useMemo } from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  useTheme,
  Avatar,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  LinearProgress
} from '@mui/material';
import {
  People as PeopleIcon,
  ShoppingBag as OrderIcon,
  AttachMoney as MoneyIcon,
  TrendingUp as TrendingUpIcon,
  ArrowUpward as ArrowUpwardIcon,
  ArrowDownward as ArrowDownwardIcon
} from '@mui/icons-material';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line, Bar } from 'react-chartjs-2';
import { useI18n } from '../contexts/I18nContext';

// Регистрация компонентов Chart.js
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

// Компонент виджета статистики
const StatCard = ({ title, value, icon, trend, color, trendValue }: any) => {
  const theme = useTheme();
  
  return (
    <Card sx={{ height: '100%', position: 'relative', overflow: 'visible' }}>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
          <Box>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4" fontWeight="bold">
              {value}
            </Typography>
          </Box>
          <Avatar
            variant="rounded"
            sx={{
              bgcolor: `${color}.light`,
              color: `${color}.main`,
              width: 48,
              height: 48,
            }}
          >
            {icon}
          </Avatar>
        </Box>
        
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          {trend === 'up' ? (
             <ArrowUpwardIcon color="success" fontSize="small" />
          ) : (
             <ArrowDownwardIcon color="error" fontSize="small" />
          )}
          <Typography
            variant="body2"
            sx={{
              color: trend === 'up' ? 'success.main' : 'error.main',
              fontWeight: 'bold',
              mr: 1
            }}
          >
            {trendValue}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            since last month
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
};

const Dashboard = () => {
  const { t } = useI18n();
  const theme = useTheme();

  // Данные для графиков (фиктивные)
  const lineChartData = useMemo(() => ({
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'],
    datasets: [
      {
        label: 'Users',
        data: [65, 59, 80, 81, 56, 55, 40],
        fill: true,
        backgroundColor: theme.palette.mode === 'light' ? 'rgba(63, 81, 181, 0.2)' : 'rgba(63, 81, 181, 0.5)',
        borderColor: theme.palette.primary.main,
        tension: 0.4,
      },
    ],
  }), [theme.palette.mode]);

  const barChartData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'Sales',
        data: [12, 19, 3, 5, 2, 3, 15],
        backgroundColor: theme.palette.secondary.main,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top' as const,
      },
    },
    scales: {
      y: {
        grid: {
          color: theme.palette.divider,
        }
      },
      x: {
        grid: {
          display: false
        }
      }
    }
  };

  return (
    <Box>
      <Typography variant="h4" fontWeight="bold" sx={{ mb: 4 }}>
        {t('dashboard')}
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Users"
            value="1,245"
            icon={<PeopleIcon />}
            trend="up"
            color="primary"
            trendValue="+14%"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Orders"
            value="452"
            icon={<OrderIcon />}
            trend="down"
            color="secondary"
            trendValue="-5%"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Revenue"
            value="$12,450"
            icon={<MoneyIcon />}
            trend="up"
            color="success"
            trendValue="+24%"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Growth"
            value="18.5%"
            icon={<TrendingUpIcon />}
            trend="up"
            color="warning"
            trendValue="+2%"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              User Activity
            </Typography>
            <Box sx={{ height: 300 }}>
              <Line options={chartOptions} data={lineChartData} />
            </Box>
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Sales Overview
            </Typography>
            <Box sx={{ height: 300, display: 'flex', alignItems: 'center' }}>
              <Bar options={chartOptions} data={barChartData} />
            </Box>
          </Paper>
        </Grid>
        
        {/* Recent Transactions Table */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
             <Typography variant="h6" gutterBottom fontWeight="bold">
              Recent Transactions
            </Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>User</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell align="right">Amount</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {[1, 2, 3, 4, 5].map((item) => (
                    <TableRow key={item} hover>
                      <TableCell>#{2000 + item}</TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                          <Avatar sx={{ width: 32, height: 32, bgcolor: 'primary.light', fontSize: 14 }}>U{item}</Avatar>
                          <Typography variant="body2">User {item}</Typography>
                        </Box>
                      </TableCell>
                      <TableCell>2024-01-0{item}</TableCell>
                      <TableCell>
                        <Chip 
                          label={item % 2 === 0 ? "Completed" : "Pending"} 
                          color={item % 2 === 0 ? "success" : "warning"} 
                          size="small" 
                          variant="outlined" 
                        />
                      </TableCell>
                      <TableCell align="right">${(item * 150).toFixed(2)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
