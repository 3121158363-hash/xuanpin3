// frontend/src/pages/ResultsPage.tsx
import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Card, CardContent, Typography, Box, Grid, CircularProgress } from '@mui/material';
import apiClient from '../services/api'; // Import the central apiClient
import {
  Star, TrendingUp, MonetizationOn, People, VpnKey,
} from '@mui/icons-material';

const ResultsPage: React.FC = () => {
  const { searchId } = useParams<{ searchId: string }>(); // Specify type for useParams
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!searchId) return;

    const fetchResults = async () => {
      try {
        setLoading(true);
        // Use the apiClient. The interceptor handles the auth token automatically.
        const response = await apiClient.get(`/search/${searchId}/results/`);
        setResults(response.data);
        setError(null);
      } catch (err) {
        console.error('Failed to fetch results:', err);
        setError('Failed to load results. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    // Example of polling, you might want a more robust solution like WebSockets in a real app
    const intervalId = setInterval(() => {
      // Assuming you want to stop polling once results are found or after a timeout
      if (results) {
        clearInterval(intervalId);
      } else {
        fetchResults();
      }
    }, 5000); // Poll every 5 seconds

    fetchResults(); // Initial fetch

    return () => clearInterval(intervalId); // Cleanup on component unmount
  }, [searchId, results]);

  if (loading) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}><CircularProgress /></Box>;
  }

  if (error) {
    return <Typography color="error" sx={{ textAlign: 'center', mt: 4 }}>{error}</Typography>;
  }

  if (!results) {
    return <Typography sx={{ textAlign: 'center', mt: 4 }}>No results found or still processing. The page will auto-refresh.</Typography>;
  }

  const { crippsscore } = results;

  // Check if crippsscore exists and has the expected properties before rendering
  if (!crippsscore) {
    return <Typography sx={{ textAlign: 'center', mt: 4 }}>Result analysis is still in progress. The page will auto-refresh.</Typography>;
  }


  const scoreCards = [
    { title: 'Competition', score: crippsscore.c_score, icon: <People /> },
    { title: 'Reach', score: crippsscore.r_score, icon: <TrendingUp /> },
    { title: 'Impact', score: crippsscore.i_score, icon: <Star /> },
    { title: 'Profitability', score: crippsscore.p_score, icon: <MonetizationOn /> },
    { title: 'Supply Chain', score: crippsscore.s_score, icon: <VpnKey /> },
  ];

  return (
    <Box sx={{ p: 4 }}>
      <Typography variant="h4" sx={{ mb: 4 }}>
        Results for "{results.product_name || 'your keyword'}"
      </Typography>
      <Grid container spacing={4}>
        <Grid item xs={12}>
          <Card sx={{
            background: 'linear-gradient(45deg, #FE6B8B 30%, #FF8E53 90%)',
            color: 'white',
            textAlign: 'center',
          }}>
            <CardContent>
              <Typography variant="h2">{crippsscore.final_score?.toFixed(2) ?? 'N/A'}</Typography>
              <Typography variant="h6">Final C.R.I.P.P.S. Score</Typography>
            </CardContent>
          </Card>
        </Grid>
        {scoreCards.map((item) => (
          <Grid item xs={12} sm={6} md={4} key={item.title}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                {item.icon}
                <Typography variant="h5">{item.score?.toFixed(2) ?? 'N/A'}</Typography>
                <Typography variant="subtitle1">{item.title}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
};

export default ResultsPage;
