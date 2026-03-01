import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import axios from 'axios';
import App from './App';

vi.mock('axios');

describe('App Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders the header with title', () => {
    render(<App />);
    expect(screen.getByText('🌍 Carbon Footprint Tracker')).toBeInTheDocument();
  });

  it('has navigation buttons for all pages', () => {
    render(<App />);
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Calculator')).toBeInTheDocument();
    expect(screen.getByText('Marketplace')).toBeInTheDocument();
  });

  it('shows Dashboard by default', () => {
    render(<App />);
    expect(screen.getByText('Your Carbon Dashboard')).toBeInTheDocument();
  });

  it('navigates to Calculator when button is clicked', () => {
    render(<App />);
    fireEvent.click(screen.getByText('Calculator'));
    expect(screen.getByText('Carbon Footprint Calculator')).toBeInTheDocument();
  });

  it('navigates to Marketplace when button is clicked', () => {
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    expect(screen.getByText('Carbon Offset Marketplace')).toBeInTheDocument();
  });
});

describe('Dashboard Component', () => {
  const mockStats = {
    total_emissions: 1000.5,
    monthly_average: 83.37,
    annual_total: 1000.5,
    by_category: {
      transportation: 500,
      energy: 300,
      food: 150,
      waste: 50.5
    }
  };

  it('displays carbon statistics correctly', () => {
    render(<App />);
    axios.get.mockResolvedValue({ data: mockStats });
    
    waitFor(() => {
      expect(screen.getByText('Total Emissions')).toBeInTheDocument();
      expect(screen.getByText('1000.50')).toBeInTheDocument();
    });
  });

  it('shows loading state when fetching stats', () => {
    axios.get.mockImplementation(() => new Promise(() => {}));
    render(<App />);
    
    expect(screen.getByText('Loading statistics...')).toBeInTheDocument();
  });

  it('displays category breakdown', () => {
    render(<App />);
    axios.get.mockResolvedValue({ data: mockStats });
    
    waitFor(() => {
      expect(screen.getByText('By Category')).toBeInTheDocument();
    });
  });
});

describe('Calculator Component', () => {
  const mockCalculationResult = {
    breakdown: {
      transportation: 41.0,
      electricity: 192.5,
      natural_gas: 53.0,
      water: 70.0
    },
    total_kg_co2e: 356.5,
    total_metric_tons: 0.3565
  };

  it('renders all input fields', () => {
    render(<App />);
    fireEvent.click(screen.getByText('Calculator'));
    
    expect(screen.getByDisplayValue('Transportation (miles)')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Electricity (kWh)')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Natural Gas (therms)')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Water (gallons)')).toBeInTheDocument();
  });

  it('calculates emissions on button click', async () => {
    axios.post.mockResolvedValue({ data: mockCalculationResult });
    render(<App />);
    fireEvent.click(screen.getByText('Calculator'));
    
    const inputs = screen.getAllByRole('spinbutton');
    fireEvent.change(inputs[0], { target: { value: '100' } });
    fireEvent.change(inputs[1], { target: { value: '500' } });
    
    fireEvent.click(screen.getByText('Calculate Emissions'));
    
    await waitFor(() => {
      expect(screen.getByText(/356.5/)).toBeInTheDocument();
    });
  });

  it('handles calculation errors gracefully', async () => {
    axios.post.mockRejectedValue(new Error('Calculation failed'));
    const consoleSpy = vi.spyOn(console, 'error').mockImplementation();
    
    render(<App />);
    fireEvent.click(screen.getByText('Calculator'));
    fireEvent.click(screen.getByText('Calculate Emissions'));
    
    await waitFor(() => {
      expect(consoleSpy).toHaveBeenCalledWith(
        'Error calculating emissions:',
        expect.any(Error)
      );
    });
    
    consoleSpy.mockRestore();
  });

  it('displays zero values correctly', async () => {
    const zeroResult = {
      breakdown: {
        transportation: 0,
        electricity: 0,
        natural_gas: 0,
        water: 0
      },
      total_kg_co2e: 0,
      total_metric_tons: 0
    };
    
    axios.post.mockResolvedValue({ data: zeroResult });
    render(<App />);
    fireEvent.click(screen.getByText('Calculator'));
    fireEvent.click(screen.getByText('Calculate Emissions'));
    
    await waitFor(() => {
      expect(screen.getByText(/0.00/)).toBeInTheDocument();
    });
  });
});

describe('Marketplace Component', () => {
  const mockOffsets = [
    {
      id: 1,
      title: 'Reforestation Project',
      description: 'Plant trees in Amazon',
      category: 'reforestation',
      co2_reduction_per_unit: 100,
      price_per_unit: 10,
      available_units: 500,
      provider: 'EcoTrust',
      verified: true
    },
    {
      id: 2,
      title: 'Solar Farm',
      description: 'Build solar panels',
      category: 'renewable_energy',
      co2_reduction_per_unit: 200,
      price_per_unit: 15,
      available_units: 300,
      provider: 'SolarCorp',
      verified: true
    }
  ];

  it('displays list of offsets', async () => {
    axios.get.mockResolvedValue({ data: mockOffsets });
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      expect(screen.getByText('Reforestation Project')).toBeInTheDocument();
      expect(screen.getByText('Solar Farm')).toBeInTheDocument();
    });
  });

  it('shows purchase buttons for available offsets', async () => {
    axios.get.mockResolvedValue({ data: mockOffsets });
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      const purchaseButtons = screen.getAllByText('Purchase');
      expect(purchaseButtons.length).toBeGreaterThan(0);
    });
  });

  it('disables purchase button for sold out items', async () => {
    const soldOutOffsets = [
      { ...mockOffsets[0], available_units: 0 }
    ];
    
    axios.get.mockResolvedValue({ data: soldOutOffsets });
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      const soldOutButton = screen.getByText('Sold Out');
      expect(soldOutButton).toBeDisabled();
    });
  });

  it('handles offset purchase', async () => {
    axios.get.mockResolvedValue({ data: mockOffsets });
    axios.post.mockResolvedValue({
      data: {
        message: 'Successfully purchased 1 unit',
        cost_usd: 10,
        co2_offset_kg: 100
      }
    });
    
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      const purchaseButtons = screen.getAllByText('Purchase');
      fireEvent.click(purchaseButtons[0]);
    });
    
    await waitFor(() => {
      expect(screen.getByText(/Successfully purchased/i)).toBeInTheDocument();
    });
  });

  it('displays offset details correctly', async () => {
    axios.get.mockResolvedValue({ data: mockOffsets });
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      expect(screen.getByText('Category: reforestation')).toBeInTheDocument();
      expect(screen.getByText('Price: $10 per unit')).toBeInTheDocument();
      expect(screen.getByText('Available: 500 units')).toBeInTheDocument();
    });
  });

  it('handles purchase errors gracefully', async () => {
    axios.get.mockResolvedValue({ data: mockOffsets });
    axios.post.mockRejectedValue(new Error('Purchase failed'));
    const alertSpy = vi.spyOn(window, 'alert').mockImplementation();
    
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      const purchaseButtons = screen.getAllByText('Purchase');
      fireEvent.click(purchaseButtons[0]);
    });
    
    await waitFor(() => {
      expect(alertSpy).toHaveBeenCalledWith('Error purchasing offset');
    });
    
    alertSpy.mockRestore();
  });
});

describe('API Integration', () => {
  it('makes correct API calls to dashboard stats endpoint', async () => {
    axios.get.mockResolvedValue({
      data: {
        total_emissions: 1000,
        monthly_average: 83.33,
        annual_total: 1000,
        by_category: {}
      }
    });
    
    render(<App />);
    
    await waitFor(() => {
      expect(axios.get).toHaveBeenCalledWith(
        expect.stringContaining('/api/carbon/stats/')
      );
    });
  });

  it('makes correct API calls to marketplace endpoint', async () => {
    axios.get.mockResolvedValue({ data: [] });
    render(<App />);
    fireEvent.click(screen.getByText('Marketplace'));
    
    await waitFor(() => {
      expect(axios.get).toHaveBeenCalledWith(
        expect.stringContaining('/api/marketplace/offsets')
      );
    });
  });

  it('includes correct parameters in calculation request', async () => {
    axios.post.mockResolvedValue({
      data: {
        breakdown: {},
        total_kg_co2e: 0,
        total_metric_tons: 0
      }
    });
    
    render(<App />);
    fireEvent.click(screen.getByText('Calculator'));
    
    const inputs = screen.getAllByRole('spinbutton');
    fireEvent.change(inputs[0], { target: { value: '100' } });
    fireEvent.click(screen.getByText('Calculate Emissions'));
    
    await waitFor(() => {
      expect(axios.post).toHaveBeenCalledWith(
        expect.stringContaining('/api/carbon/calculate'),
        expect.objectContaining({
          transportation_miles: 100
        })
      );
    });
  });
});
