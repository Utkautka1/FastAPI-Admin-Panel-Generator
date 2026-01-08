import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link as RouterLink } from 'react-router-dom';
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Grid,
  CircularProgress,
  FormControlLabel,
  Checkbox,
  Breadcrumbs,
  Link,
  Card,
  CardContent,
  Stack,
  Divider
} from '@mui/material';
import { Save as SaveIcon, ArrowBack as ArrowBackIcon } from '@mui/icons-material';
import { useSnackbar } from 'notistack';
import { axiosInstance } from '../contexts/AuthContext';
import { useI18n } from '../contexts/I18nContext';

const ModelDetail = () => {
  const { modelName, id } = useParams<{ modelName: string; id: string }>();
  const navigate = useNavigate();
  const { t } = useI18n();
  const { enqueueSnackbar } = useSnackbar();

  const [formData, setFormData] = useState<any>({});
  const [loading, setLoading] = useState(false);
  const [schema, setSchema] = useState<any>(null); // Здесь должна быть схема полей (метаданные)

  const isNew = id === 'new';

  useEffect(() => {
    // В реальном проекте здесь нужно загружать метаданные модели (типы полей, валидация)
    // Сейчас мы просто загружаем данные если это редактирование, и пытаемся угадать типы
    const fetchItem = async () => {
      if (isNew) return;
      
      setLoading(true);
      try {
        const response = await axiosInstance.get(`/admin/${modelName}/${id}`);
        setFormData(response.data);
      } catch (error) {
        console.error('Error fetching item:', error);
        enqueueSnackbar('Error fetching item details', { variant: 'error' });
        navigate(`/models/${modelName}`);
      } finally {
        setLoading(false);
      }
    };

    fetchItem();
  }, [modelName, id, isNew, navigate, enqueueSnackbar]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev: any) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (isNew) {
        await axiosInstance.post(`/admin/${modelName}/`, formData);
        enqueueSnackbar('Item created successfully', { variant: 'success' });
      } else {
        await axiosInstance.put(`/admin/${modelName}/${id}`, formData);
        enqueueSnackbar('Item updated successfully', { variant: 'success' });
      }
      navigate(`/models/${modelName}`);
    } catch (error: any) {
      console.error('Error saving item:', error);
      enqueueSnackbar(`Error saving item: ${error.response?.data?.detail || error.message}`, { variant: 'error' });
    } finally {
      setLoading(false);
    }
  };

  // Простая генерация полей на основе данных (для прототипа)
  // В продакшене лучше использовать JSON Schema или метаданные с бэкенда
  const fields = isNew 
    ? [
        { name: 'email', label: 'Email', type: 'email' },
        { name: 'username', label: 'Username', type: 'text' },
        { name: 'full_name', label: 'Full Name', type: 'text' },
        { name: 'password', label: 'Password', type: 'password' },
        { name: 'is_active', label: 'Is Active', type: 'checkbox' },
        { name: 'is_superuser', label: 'Is Superuser', type: 'checkbox' },
      ] // Хардкод для User, так как метаданных нет
    : Object.keys(formData).filter(key => !['id', 'created_at', 'updated_at', 'hashed_password'].includes(key)).map(key => ({
        name: key,
        label: key.charAt(0).toUpperCase() + key.slice(1).replace(/_/g, ' '),
        type: typeof formData[key] === 'boolean' ? 'checkbox' : 'text',
        value: formData[key]
    }));

  if (loading && !isNew) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}><CircularProgress /></Box>;
  }

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 3 }}>
        <Button 
            component={RouterLink} 
            to={`/models/${modelName}`}
            startIcon={<ArrowBackIcon />}
            variant="outlined"
            sx={{ borderRadius: 2 }}
        >
            Back
        </Button>
        <Breadcrumbs aria-label="breadcrumb">
            <Link underline="hover" color="inherit" component={RouterLink} to="/">
                Admin
            </Link>
            <Link underline="hover" color="inherit" component={RouterLink} to={`/models/${modelName}`}>
                {modelName}
            </Link>
            <Typography color="text.primary">{isNew ? 'Create New' : `Edit #${id}`}</Typography>
        </Breadcrumbs>
      </Stack>

      <Paper sx={{ p: 4, borderRadius: 3 }}>
        <Typography variant="h5" fontWeight="bold" gutterBottom sx={{ mb: 3 }}>
          {isNew ? `Create New ${modelName}` : `Edit ${modelName} #${id}`}
        </Typography>
        
        <Divider sx={{ mb: 4 }} />

        <form onSubmit={handleSubmit}>
          <Grid container spacing={3}>
            {fields.map((field) => (
              <Grid item xs={12} md={6} key={field.name}>
                {field.type === 'checkbox' ? (
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={formData[field.name] || false}
                        onChange={handleChange}
                        name={field.name}
                        color="primary"
                      />
                    }
                    label={field.label}
                  />
                ) : (
                  <TextField
                    fullWidth
                    label={field.label}
                    name={field.name}
                    type={field.type}
                    value={formData[field.name] || ''}
                    onChange={handleChange}
                    variant="outlined"
                    InputLabelProps={{ shrink: true }} // Чтобы метка не перекрывала значение
                  />
                )}
              </Grid>
            ))}
            
            <Grid item xs={12}>
                <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mt: 2 }}>
                    <Button 
                        variant="outlined" 
                        color="secondary"
                        onClick={() => navigate(`/models/${modelName}`)}
                    >
                        Cancel
                    </Button>
                    <Button
                        type="submit"
                        variant="contained"
                        color="primary"
                        startIcon={loading ? <CircularProgress size={20} /> : <SaveIcon />}
                        disabled={loading}
                        size="large"
                        sx={{ px: 4 }}
                    >
                        {t('save')}
                    </Button>
                </Box>
            </Grid>
          </Grid>
        </form>
      </Paper>
    </Box>
  );
};

export default ModelDetail;
