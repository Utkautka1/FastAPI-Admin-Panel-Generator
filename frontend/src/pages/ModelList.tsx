import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link as RouterLink } from 'react-router-dom';
import {
  Box,
  Paper,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  IconButton,
  TextField,
  InputAdornment,
  TablePagination,
  Chip,
  Menu,
  MenuItem,
  ListItemIcon,
  Tooltip,
  CircularProgress,
  Stack,
  FormControl,
  InputLabel,
  Select,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Search as SearchIcon,
  FilterList as FilterListIcon,
  MoreVert as MoreVertIcon,
  Download as DownloadIcon,
  ArrowUpward as ArrowUpwardIcon,
  ArrowDownward as ArrowDownwardIcon,
} from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { axiosInstance } from '../contexts/AuthContext'; // Импортируем настроенный axios
import { useI18n } from '../contexts/I18nContext';
import { useTheme } from '../contexts/ThemeContext';

interface Column {
  id: string;
  label: string;
  minWidth?: number;
  align?: 'right' | 'left' | 'center';
  format?: (value: any) => string | JSX.Element;
}

const ModelList = () => {
  const { modelName } = useParams<{ modelName: string }>();
  const { t } = useI18n();
  const { enqueueSnackbar } = useSnackbar();
  const theme = useTheme();

  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState('');
  const [orderBy, setOrderBy] = useState('id');
  const [order, setOrder] = useState<'asc' | 'desc'>('asc');
  
  // Для меню экспорта
  const [anchorElExport, setAnchorElExport] = useState<null | HTMLElement>(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const skip = page * rowsPerPage;
      let url = `/admin/${modelName}/?skip=${skip}&limit=${rowsPerPage}`;
      if (search) {
        url += `&search=${search}`;
      }
      if (orderBy) {
        url += `&ordering=${order === 'desc' ? '-' : ''}${orderBy}`;
      }
      
      const response = await axiosInstance.get(url);
      setData(response.data.items);
      setTotal(response.data.total);
    } catch (error) {
      console.error('Error fetching data:', error);
      enqueueSnackbar('Error fetching data', { variant: 'error' });
    } finally {
      setLoading(false);
    }
  }, [modelName, page, rowsPerPage, search, orderBy, order, enqueueSnackbar]);

  useEffect(() => {
    setPage(0); // Сброс страницы при смене модели
  }, [modelName]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleChangePage = (event: unknown, newPage: number) => {
    setPage(newPage);
  };

  const handleChangeRowsPerPage = (event: React.ChangeEvent<HTMLInputElement>) => {
    setRowsPerPage(+event.target.value);
    setPage(0);
  };

  const handleSort = (property: string) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  const handleDelete = async (id: number) => {
    if (window.confirm(t('confirm_delete'))) {
      try {
        await axiosInstance.delete(`/admin/${modelName}/${id}`);
        enqueueSnackbar('Item deleted successfully', { variant: 'success' });
        fetchData();
      } catch (error) {
        console.error('Error deleting item:', error);
        enqueueSnackbar('Error deleting item', { variant: 'error' });
      }
    }
  };

  const handleExport = async (format: 'csv' | 'xlsx' | 'pdf') => {
      try {
          const response = await axiosInstance.get(`/admin/${modelName}/export/${format}`, {
              responseType: 'blob',
          });
          const url = window.URL.createObjectURL(new Blob([response.data]));
          const link = document.createElement('a');
          link.href = url;
          link.setAttribute('download', `${modelName}_export.${format}`);
          document.body.appendChild(link);
          link.click();
          link.remove();
          setAnchorElExport(null);
      } catch (error) {
          console.error('Error exporting data:', error);
          enqueueSnackbar('Error exporting data', { variant: 'error' });
      }
  };

  // Определение колонок динамически (упрощенно, в идеале метаданные должны приходить с бэка)
  const columns: Column[] = data.length > 0 
    ? Object.keys(data[0]).map(key => ({
        id: key,
        label: key.charAt(0).toUpperCase() + key.slice(1).replace(/_/g, ' '),
        format: (value: any) => {
            if (typeof value === 'boolean') {
                return (
                    <Chip 
                        label={value ? "Yes" : "No"} 
                        color={value ? "success" : "default"} 
                        size="small" 
                        variant="soft" // Note: variant="soft" might need custom theme support or use "filled"/"outlined"
                        sx={{ borderRadius: 1 }}
                    />
                );
            }
            if (key === 'created_at' || key === 'updated_at') {
                return new Date(value).toLocaleDateString();
            }
            if (typeof value === 'string' && value.length > 50) {
                return value.substring(0, 50) + '...';
            }
            return value;
        }
    }))
    : [];

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" fontWeight="bold">
          {modelName ? modelName.charAt(0).toUpperCase() + modelName.slice(1) : 'Model'} List
        </Typography>
        <Stack direction="row" spacing={2}>
           {/* Export Button */}
           <Button
            variant="outlined"
            startIcon={<DownloadIcon />}
            onClick={(e) => setAnchorElExport(e.currentTarget)}
          >
            Export
          </Button>
          <Menu
            anchorEl={anchorElExport}
            open={Boolean(anchorElExport)}
            onClose={() => setAnchorElExport(null)}
          >
            <MenuItem onClick={() => handleExport('csv')}>CSV</MenuItem>
            <MenuItem onClick={() => handleExport('xlsx')}>Excel</MenuItem>
             <MenuItem onClick={() => handleExport('pdf')}>PDF</MenuItem>
          </Menu>

          <Button
            variant="contained"
            startIcon={<AddIcon />}
            component={RouterLink}
            to={`/models/${modelName}/new`}
          >
            {t('create_new')}
          </Button>
        </Stack>
      </Box>

      <Paper sx={{ width: '100%', mb: 2, p: 2, overflow: 'hidden' }}>
        {/* Toolbar */}
        <Box sx={{ display: 'flex', gap: 2, mb: 3, flexWrap: 'wrap' }}>
            <TextField
                label={t('search')}
                variant="outlined"
                size="small"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter') fetchData(); }}
                InputProps={{
                    startAdornment: (
                        <InputAdornment position="start">
                            <SearchIcon color="action" />
                        </InputAdornment>
                    ),
                }}
                sx={{ flexGrow: 1, maxWidth: 400 }}
            />
             {/* Дополнительные фильтры могут быть здесь */}
        </Box>

        <TableContainer sx={{ maxHeight: 'calc(100vh - 350px)' }}>
          <Table stickyHeader aria-label="sticky table">
            <TableHead>
              <TableRow>
                {columns.map((column) => (
                  <TableCell
                    key={column.id}
                    align={column.align}
                    style={{ minWidth: column.minWidth }}
                    sortDirection={orderBy === column.id ? order : false}
                  >
                     <Box 
                        sx={{ 
                            display: 'flex', 
                            alignItems: 'center', 
                            cursor: 'pointer',
                            '&:hover': { color: 'primary.main' }
                        }}
                        onClick={() => handleSort(column.id)}
                     >
                        {column.label}
                        {orderBy === column.id ? (
                            order === 'desc' ? <ArrowDownwardIcon fontSize="small" sx={{ ml: 0.5 }}/> : <ArrowUpwardIcon fontSize="small" sx={{ ml: 0.5 }}/>
                        ) : null}
                     </Box>
                  </TableCell>
                ))}
                <TableCell align="right">Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {loading ? (
                 <TableRow>
                    <TableCell colSpan={columns.length + 1} align="center" sx={{ py: 10 }}>
                        <CircularProgress />
                    </TableCell>
                 </TableRow>
              ) : data.length === 0 ? (
                 <TableRow>
                    <TableCell colSpan={columns.length + 1} align="center" sx={{ py: 5 }}>
                        <Typography color="text.secondary">No data found</Typography>
                    </TableCell>
                 </TableRow>
              ) : (
                data.map((row) => {
                  return (
                    <TableRow hover role="checkbox" tabIndex={-1} key={row.id}>
                      {columns.map((column) => {
                        const value = row[column.id];
                        return (
                          <TableCell key={column.id} align={column.align}>
                            {column.format ? column.format(value) : value}
                          </TableCell>
                        );
                      })}
                      <TableCell align="right">
                        <Tooltip title="Edit">
                            <IconButton component={RouterLink} to={`/models/${modelName}/${row.id}`} color="primary">
                                <EditIcon />
                            </IconButton>
                        </Tooltip>
                        <Tooltip title="Delete">
                            <IconButton onClick={() => handleDelete(row.id)} color="error">
                                <DeleteIcon />
                            </IconButton>
                        </Tooltip>
                      </TableCell>
                    </TableRow>
                  );
                })
              )}
            </TableBody>
          </Table>
        </TableContainer>
        <TablePagination
          rowsPerPageOptions={[10, 25, 100]}
          component="div"
          count={total}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={handleChangePage}
          onRowsPerPageChange={handleChangeRowsPerPage}
        />
      </Paper>
    </Box>
  );
};

export default ModelList;
