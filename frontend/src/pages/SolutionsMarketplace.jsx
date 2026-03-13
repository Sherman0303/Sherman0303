import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ArrowLeft, ShoppingBag, Layers, Wind, Thermometer, Droplet, Sun, Zap, ExternalLink } from 'lucide-react';
import axios from 'axios';
import { API } from '@/App';

const CATEGORY_ICONS = {
  insulation: Layers,
  windows: Wind,
  airtightness: Droplet,
  ventilation: Wind,
  heating: Thermometer,
  thermal_bridges: Layers,
  renewables: Sun
};

const SolutionsMarketplace = () => {
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [retrofitKits, setRetrofitKits] = useState({});

  useEffect(() => {
    loadCategories();
    loadRetrofitKits();
  }, []);

  useEffect(() => {
    if (selectedCategory) {
      loadProducts(selectedCategory);
    }
  }, [selectedCategory]);

  const loadCategories = async () => {
    try {
      const res = await axios.get(`${API}/marketplace/categories`);
      setCategories(res.data);
      if (res.data.length > 0) {
        setSelectedCategory(res.data[0].id);
      }
    } catch (e) {
      console.error('Failed to load categories');
    } finally {
      setLoading(false);
    }
  };

  const loadProducts = async (category) => {
    try {
      const res = await axios.get(`${API}/marketplace/products/${category}`);
      setProducts(res.data);
    } catch (e) {
      console.error('Failed to load products');
    }
  };

  const loadRetrofitKits = async () => {
    try {
      const [standard, deep, passive] = await Promise.all([
        axios.get(`${API}/marketplace/kit/standard`),
        axios.get(`${API}/marketplace/kit/deep`),
        axios.get(`${API}/marketplace/kit/passive`)
      ]);
      setRetrofitKits({
        standard: standard.data,
        deep: deep.data,
        passive: passive.data
      });
    } catch (e) {
      console.error('Failed to load kits');
    }
  };

  const getCategoryIcon = (categoryId) => {
    const IconComponent = CATEGORY_ICONS[categoryId] || ShoppingBag;
    return IconComponent;
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card/50 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div className="flex items-center gap-2">
              <ShoppingBag className="w-5 h-5 text-primary" />
              <span className="font-semibold" style={{ fontFamily: 'Barlow Condensed' }}>
                SOLUTIONS MARKETPLACE
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2" style={{ fontFamily: 'Barlow Condensed' }}>
            RETROFIT SOLUTIONS MARKETPLACE
          </h1>
          <p className="text-muted-foreground">
            Discover professional retrofit products used by contractors and specifiers
          </p>
        </div>

        <Tabs defaultValue="products" className="space-y-6">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="products" data-testid="products-tab">Browse Products</TabsTrigger>
            <TabsTrigger value="kits" data-testid="kits-tab">Retrofit Kits</TabsTrigger>
          </TabsList>

          <TabsContent value="products" className="space-y-6">
            {/* Category Pills */}
            <div className="flex flex-wrap gap-2">
              {categories.map((cat) => {
                const Icon = getCategoryIcon(cat.id);
                return (
                  <Button
                    key={cat.id}
                    variant={selectedCategory === cat.id ? "default" : "outline"}
                    size="sm"
                    onClick={() => setSelectedCategory(cat.id)}
                    className="gap-2"
                  >
                    <Icon className="w-4 h-4" />
                    {cat.name}
                    <Badge variant="secondary" className="ml-1">{cat.product_count}</Badge>
                  </Button>
                );
              })}
            </div>

            {/* Products Grid */}
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {products.map((product) => (
                <Card key={product.id} className="bg-card border-border hover:border-primary/30 transition-colors">
                  <CardHeader className="pb-2">
                    <div className="flex items-start justify-between">
                      <div>
                        <CardTitle className="text-lg">{product.name}</CardTitle>
                        <p className="text-sm text-primary">{product.brand}</p>
                      </div>
                      {product.certified_passive_house && (
                        <Badge className="bg-emerald-500">PHI Certified</Badge>
                      )}
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <p className="text-sm text-muted-foreground">{product.description}</p>
                    
                    {/* Key specs */}
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      {product.thermal_conductivity && (
                        <div className="p-2 bg-muted rounded">
                          <div className="text-xs text-muted-foreground">λ value</div>
                          <div className="font-medium">{product.thermal_conductivity} W/mK</div>
                        </div>
                      )}
                      {product.u_value && (
                        <div className="p-2 bg-muted rounded">
                          <div className="text-xs text-muted-foreground">U-value</div>
                          <div className="font-medium">{product.u_value} W/m²K</div>
                        </div>
                      )}
                      {product.heat_recovery_efficiency && (
                        <div className="p-2 bg-muted rounded">
                          <div className="text-xs text-muted-foreground">Heat Recovery</div>
                          <div className="font-medium">{product.heat_recovery_efficiency}%</div>
                        </div>
                      )}
                      {product.cop_at_7_35 && (
                        <div className="p-2 bg-muted rounded">
                          <div className="text-xs text-muted-foreground">COP @7/35°C</div>
                          <div className="font-medium">{product.cop_at_7_35}</div>
                        </div>
                      )}
                    </div>

                    {/* Price range */}
                    {product.price_range && (
                      <div className="flex items-center justify-between pt-2 border-t border-border">
                        <span className="text-sm text-muted-foreground">Price range</span>
                        <span className="font-medium">
                          €{product.price_range.min} - €{product.price_range.max}/{product.price_range.unit}
                        </span>
                      </div>
                    )}

                    {/* Tags */}
                    <div className="flex flex-wrap gap-1">
                      {product.sustainability_rating && (
                        <Badge variant="outline" className="text-xs">
                          Sustainability: {product.sustainability_rating}
                        </Badge>
                      )}
                      {product.fire_rating && (
                        <Badge variant="outline" className="text-xs">
                          Fire: {product.fire_rating}
                        </Badge>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="kits" className="space-y-6">
            <div className="grid md:grid-cols-3 gap-6">
              {Object.entries(retrofitKits).map(([level, kit]) => (
                <Card key={level} className={`border-2 ${
                  level === 'passive' ? 'border-emerald-500/50' : 
                  level === 'deep' ? 'border-primary/50' : 'border-border'
                }`}>
                  <CardHeader>
                    <CardTitle>{kit.kit_name}</CardTitle>
                    <div className="text-sm text-muted-foreground">
                      Target U-value: {kit.target_specifications?.wall_u_value} W/m²K
                    </div>
                    <div className="text-sm text-muted-foreground">
                      Target airtightness: {kit.target_specifications?.airtightness_ach50} ACH50
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {kit.products_by_category && Object.entries(kit.products_by_category).map(([category, products]) => (
                      <div key={category}>
                        <div className="text-sm font-medium text-primary mb-2 capitalize">
                          {category.replace(/_/g, ' ')}
                        </div>
                        <div className="space-y-1">
                          {products.filter(p => p).map((product, i) => (
                            <div key={i} className="text-sm p-2 bg-muted rounded flex items-center justify-between">
                              <span>{product.name}</span>
                              <span className="text-xs text-muted-foreground">{product.brand}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
};

export default SolutionsMarketplace;
