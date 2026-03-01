import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

// Export to CSV function
const exportToCSV = (data, filename) => {
  const csv = convertToCSV(data);
  const element = document.createElement("a");
  element.setAttribute("href", "data:text/csv;charset=utf-8," + encodeURIComponent(csv));
  element.setAttribute("download", filename);
  element.style.display = "none";
  document.body.appendChild(element);
  element.click();
  document.body.removeChild(element);
};

const convertToCSV = (data) => {
  if (!Array.isArray(data)) return '';
  const headers = Object.keys(data[0]);
  const csv = [headers.join(','), ...data.map(row => headers.map(field => row[field]).join(','))];
  return csv.join('\n');
};

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard');
  const [userId, setUserId] = useState(1);
  const [stats, setStats] = useState(null);
  const [offsets, setOffsets] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/carbon/stats/${userId}`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const fetchOffsets = async () => {
    try {
      const response = await axios.get(`${API_URL}/marketplace/offsets`);
      setOffsets(response.data);
    } catch (error) {
      console.error('Error fetching offsets:', error);
    }
  };

  const fetchAnalytics = async () => {
    try {
      const [trends, breakdown, impact] = await Promise.all([
        axios.get(`${API_URL}/analytics/emissions-trends/${userId}`),
        axios.get(`${API_URL}/analytics/category-breakdown/${userId}`),
        axios.get(`${API_URL}/analytics/offset-impact/${userId}`)
      ]);
      setAnalytics({
        trends: trends.data,
        breakdown: breakdown.data,
        impact: impact.data
      });
    } catch (error) {
      console.error('Error fetching analytics:', error);
    }
  };

  React.useEffect(() => {
    if (currentPage === 'dashboard') {
      fetchStats();
      fetchAnalytics();
    } else if (currentPage === 'marketplace') {
      fetchOffsets();
    }
  }, [currentPage, userId]);

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <div style={styles.headerContainer}>
          <h1 style={styles.title}>🌍 Carbon Tracker</h1>
          <button 
            style={styles.mobileMenuBtn}
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            ☰
          </button>
        </div>
        <nav style={{...styles.nav, display: mobileMenuOpen ? 'flex' : styles.nav.display}}>
          <button
            onClick={() => { setCurrentPage('dashboard'); setMobileMenuOpen(false); }}
            style={{
              ...styles.navBtn,
              backgroundColor: currentPage === 'dashboard' ? '#4CAF50' : '#ddd'
            }}
          >
            Dashboard
          </button>
          <button
            onClick={() => { setCurrentPage('calculator'); setMobileMenuOpen(false); }}
            style={{
              ...styles.navBtn,
              backgroundColor: currentPage === 'calculator' ? '#4CAF50' : '#ddd'
            }}
          >
            Calculator
          </button>
          <button
            onClick={() => { setCurrentPage('marketplace'); setMobileMenuOpen(false); }}
            style={{
              ...styles.navBtn,
              backgroundColor: currentPage === 'marketplace' ? '#4CAF50' : '#ddd'
            }}
          >
            Marketplace
          </button>
        </nav>
      </header>

      <main style={styles.main}>
        {currentPage === 'dashboard' && <Dashboard stats={stats} analytics={analytics} userId={userId} />}
        {currentPage === 'calculator' && <Calculator userId={userId} />}
        {currentPage === 'marketplace' && <Marketplace offsets={offsets} userId={userId} />}
      </main>
    </div>
  );
}

function Dashboard({ stats, analytics, userId }) {
  return (
    <div style={styles.section}>
      <div style={styles.sectionHeader}>
        <h2>Your Carbon Dashboard</h2>
        {stats && (
          <button 
            onClick={() => exportToCSV([stats], 'carbon-stats.csv')}
            style={styles.exportBtn}
          >
            📥 Export CSV
          </button>
        )}
      </div>
      {stats ? (
        <div style={styles.grid}>
          <div style={styles.card}>
            <h3>Total Emissions</h3>
            <p style={styles.bigNumber}>{stats.total_emissions.toFixed(2)}</p>
            <p>kg CO₂e</p>
          </div>
          <div style={styles.card}>
            <h3>Monthly Average</h3>
            <p style={styles.bigNumber}>{stats.monthly_average.toFixed(2)}</p>
            <p>kg CO₂e</p>
          </div>
          <div style={styles.card}>
            <h3>Annual Total</h3>
            <p style={styles.bigNumber}>{stats.annual_total.toFixed(2)}</p>
            <p>kg CO₂e</p>
          </div>
          <div style={styles.card}>
            <h3>By Category</h3>
            {Object.entries(stats.by_category).map(([cat, val]) => (
              <p key={cat}>{cat}: {val.toFixed(2)} kg</p>
            ))}
          </div>
        </div>
      ) : (
        <p>Loading statistics...</p>
      )}
      
      {analytics?.impact && (
        <div style={{...styles.card, marginTop: '20px', backgroundColor: '#e8f5e9'}}>
          <h3>🌱 Your Offset Impact</h3>
          <p>{analytics.impact.impact_summary}</p>
          <p>Cost per metric ton: ${analytics.impact.cost_per_metric_ton_usd.toFixed(2)}</p>
          {analytics.impact.carbon_neutral && <p style={{color: 'green', fontWeight: 'bold'}}>✅ Carbon Neutral!</p>}
        </div>
      )}
    </div>
  );
}

function Calculator({ userId }) {
  const [formData, setFormData] = useState({
    transportation_miles: 0,
    electricity_kwh: 0,
    natural_gas_therms: 0,
    water_gallons: 0
  });
  const [result, setResult] = useState(null);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: parseFloat(e.target.value) || 0
    });
  };

  const handleCalculate = async () => {
    try {
      const response = await axios.post(`${API_URL}/carbon/calculate`, formData);
      setResult(response.data);
    } catch (error) {
      console.error('Error calculating emissions:', error);
    }
  };

  return (
    <div style={styles.section}>
      <h2>Carbon Footprint Calculator</h2>
      <div style={styles.form}>
        <div style={styles.formGroup}>
          <label>Transportation (miles)</label>
          <input
            type="number"
            name="transportation_miles"
            value={formData.transportation_miles}
            onChange={handleChange}
          />
        </div>
        <div style={styles.formGroup}>
          <label>Electricity (kWh)</label>
          <input
            type="number"
            name="electricity_kwh"
            value={formData.electricity_kwh}
            onChange={handleChange}
          />
        </div>
        <div style={styles.formGroup}>
          <label>Natural Gas (therms)</label>
          <input
            type="number"
            name="natural_gas_therms"
            value={formData.natural_gas_therms}
            onChange={handleChange}
          />
        </div>
        <div style={styles.formGroup}>
          <label>Water (gallons)</label>
          <input
            type="number"
            name="water_gallons"
            value={formData.water_gallons}
            onChange={handleChange}
          />
        </div>
        <button onClick={handleCalculate} style={styles.button}>
          Calculate Emissions
        </button>
      </div>

      {result && (
        <div style={styles.result}>
          <h3>Results</h3>
          <p>Total: {result.total_kg_co2e.toFixed(2)} kg CO₂e</p>
          <p>({result.total_metric_tons.toFixed(3)} metric tons)</p>
          <h4>Breakdown:</h4>
          {Object.entries(result.breakdown).map(([key, val]) => (
            <p key={key}>{key}: {val.toFixed(2)} kg</p>
          ))}
        </div>
      )}
    </div>
  );
}

function Marketplace({ offsets, userId }) {
  const handlePurchase = async (offsetId) => {
    try {
      const response = await axios.post(`${API_URL}/marketplace/purchase`, {
        user_id: userId,
        offset_id: offsetId,
        units_purchased: 1
      });
      alert(`Successfully purchased 1 unit for $${response.data.cost_usd}`);
    } catch (error) {
      console.error('Error purchasing offset:', error);
      alert('Error purchasing offset');
    }
  };

  return (
    <div style={styles.section}>
      <h2>Carbon Offset Marketplace</h2>
      <div style={styles.grid}>
        {offsets.map(offset => (
          <div key={offset.id} style={styles.card}>
            <h3>{offset.title}</h3>
            <p>{offset.description}</p>
            <p>Category: {offset.category}</p>
            <p>Price: ${offset.price_per_unit} per unit</p>
            <p>Available: {offset.available_units} units</p>
            <p>CO₂ Reduction: {offset.co2_reduction_per_unit} kg/unit</p>
            <button
              onClick={() => handlePurchase(offset.id)}
              style={styles.button}
              disabled={offset.available_units === 0}
            >
              {offset.available_units > 0 ? 'Purchase' : 'Sold Out'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

const styles = {
  app: {
    fontFamily: 'Arial, sans-serif',
    backgroundColor: '#f5f5f5',
    minHeight: '100vh'
  },
  header: {
    backgroundColor: '#2c3e50',
    color: 'white',
    padding: '20px',
    position: 'sticky',
    top: 0,
    zIndex: 100
  },
  headerContainer: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center'
  },
  title: {
    margin: '0',
    fontSize: 'clamp(24px, 5vw, 32px)'
  },
  mobileMenuBtn: {
    display: 'none',
    backgroundColor: 'transparent',
    color: 'white',
    border: 'none',
    fontSize: '24px',
    cursor: 'pointer',
    '@media (max-width: 600px)': {
      display: 'block'
    }
  },
  nav: {
    marginTop: '10px',
    display: 'flex',
    justifyContent: 'center',
    gap: '10px',
    flexWrap: 'wrap',
    '@media (max-width: 600px)': {
      flexDirection: 'column',
      width: '100%'
    }
  },
  navBtn: {
    padding: '10px 20px',
    border: 'none',
    cursor: 'pointer',
    borderRadius: '4px',
    fontSize: '14px',
    flex: '1 1 auto',
    minWidth: '100px',
    '@media (max-width: 600px)': {
      width: '100%'
    }
  },
  main: {
    maxWidth: '1200px',
    margin: '20px auto',
    padding: '20px',
    '@media (max-width: 600px)': {
      padding: '10px',
      marginTop: '10px'
    }
  },
  section: {
    backgroundColor: 'white',
    padding: '20px',
    borderRadius: '8px',
    boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '20px',
    '@media (max-width: 600px)': {
      flexDirection: 'column',
      gap: '10px'
    }
  },
  exportBtn: {
    backgroundColor: '#2196F3',
    color: 'white',
    padding: '10px 15px',
    border: 'none',
    borderRadius: '4px',
    cursor: 'pointer',
    fontSize: '14px'
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
    gap: '20px',
    marginTop: '20px',
    '@media (max-width: 600px)': {
      gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
      gap: '10px'
    }
  },
  card: {
    backgroundColor: '#f9f9f9',
    padding: '20px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    '@media (max-width: 600px)': {
      padding: '15px'
    }
  },
  bigNumber: {
    fontSize: 'clamp(20px, 5vw, 28px)',
    fontWeight: 'bold',
    color: '#4CAF50',
    margin: '10px 0'
  },
  form: {
    maxWidth: '500px',
    marginTop: '20px'
  },
  formGroup: {
    marginBottom: '15px'
  },
  button: {
    backgroundColor: '#4CAF50',
    color: 'white',
    padding: '10px 20px',
    border: 'none',
    borderRadius: '4px',
    cursor: 'pointer',
    fontSize: '16px',
    width: '100%',
    '@media (max-width: 600px)': {
      fontSize: '14px'
    }
  },
  result: {
    backgroundColor: '#e8f5e9',
    padding: '15px',
    borderRadius: '4px',
    marginTop: '20px'
  }
};

export default App;
