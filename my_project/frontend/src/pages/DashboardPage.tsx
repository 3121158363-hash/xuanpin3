// frontend/src/pages/DashboardPage.tsx
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, TextField, Button, Typography, Box, Snackbar, Alert } from '@mui/material';
import apiClient from '../services/api'; // Import the central apiClient

const DashboardPage: React.FC = () => {
  const [keyword, setKeyword] = useState('');
  const [error, setError] = useState('');
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  const handleSearch = async () => {
    if (!keyword.trim()) {
      // Don't search if the keyword is empty
      return;
    }
    try {
      // Use the apiClient for the request.
      // The interceptor will automatically add the Authorization header.
      const response = await apiClient.post('/search/', { keyword });

      // Assuming the backend returns a search ID to navigate to the results page
      if (response.data && response.data.id) {
        navigate(`/results/${response.data.id}`);
      } else {
        console.error('Search response did not contain an ID:', response.data);
        setError('Search failed: Invalid response from server.');
        setOpen(true);
      }
    } catch (err) {
      console.error('Search failed:', err);
      setError('Search failed. Please try again later.');
      setOpen(true);
    }
  };

  const handleClose = (event?: React.SyntheticEvent | Event, reason?: string) => {
    if (reason === 'clickaway') {
      return;
    }
    setOpen(false);
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
      <Snackbar open={open} autoHideDuration={6000} onClose={handleClose} anchorOrigin={{ vertical: 'top', horizontal: 'center' }}>
        <Alert onClose={handleClose} severity="error" sx={{ width: '100%',  background: 'linear-gradient(45deg, #FF8E53 30%, #FE6B8B 90%)', color: 'white' }}>
          {error}
        </Alert>
      </Snackbar>
      <Card sx={{ minWidth: 400, maxWidth: 600 }}>
        <CardContent>
          <Typography variant="h5" component="div" sx={{ mb: 2 }}>
            Discover Your Next Product
          </Typography>
          <TextField
            label="Enter a keyword"
            variant="outlined"
            fullWidth
            sx={{ mb: 2 }}
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()} // Allow pressing Enter to search
          />
          <Button
            variant="contained"
            fullWidth
            onClick={handleSearch}
            sx={{
              background: 'linear-gradient(45deg, #FE6B8B 30%, #FF8E53 90%)',
              color: 'white',
            }}
          >
            Search
          </Button>
        </CardContent>
      </Card>
    </Box>
  );
};

export default DashboardPage;
