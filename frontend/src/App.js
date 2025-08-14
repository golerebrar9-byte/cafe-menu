import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Badge } from './components/ui/badge';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './components/ui/dialog';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Textarea } from './components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Coffee, ShoppingCart, Settings, Plus, Edit, Trash2, Eye, LogIn } from 'lucide-react';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

function App() {
  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [extras, setExtras] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [isAdmin, setIsAdmin] = useState(false);
  const [authToken, setAuthToken] = useState(localStorage.getItem('authToken'));
  const [showProductModal, setShowProductModal] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [loading, setLoading] = useState(true);
  
  // Auth form data
  const [authForm, setAuthForm] = useState({ username: '', password: '' });
  
  // Product form data
  const [productForm, setProductForm] = useState({
    name: '',
    description: '',
    price: '',
    category_id: '',
    image_url: '',
    available: true
  });
  
  const [editingProduct, setEditingProduct] = useState(null);

  useEffect(() => {
    fetchCategories();
    fetchProducts();
    fetchExtras();
    if (authToken) {
      setIsAdmin(true);
    }
  }, [authToken]);

  const fetchCategories = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/categories`);
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchProducts = async (categoryId = null) => {
    try {
      setLoading(true);
      const url = categoryId 
        ? `${BACKEND_URL}/api/products?category_id=${categoryId}`
        : `${BACKEND_URL}/api/products`;
      const response = await axios.get(url);
      setProducts(response.data);
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchExtras = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/extras`);
      setExtras(response.data);
    } catch (error) {
      console.error('Error fetching extras:', error);
    }
  };

  const handleCategorySelect = (category) => {
    setSelectedCategory(category);
    fetchProducts(category.id);
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post(`${BACKEND_URL}/api/auth/login`, authForm);
      const token = response.data.access_token;
      localStorage.setItem('authToken', token);
      setAuthToken(token);
      setIsAdmin(true);
      setShowAuthModal(false);
      setAuthForm({ username: '', password: '' });
    } catch (error) {
      alert('Giriş başarısız! Kullanıcı adı: admin, Şifre: SecureCafe2024!');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    setAuthToken(null);
    setIsAdmin(false);
  };

  const handleCreateProduct = async (e) => {
    e.preventDefault();
    try {
      const headers = { Authorization: `Bearer ${authToken}` };
      const productData = {
        ...productForm,
        price: parseFloat(productForm.price)
      };
      
      if (editingProduct) {
        await axios.put(`${BACKEND_URL}/api/admin/products/${editingProduct.id}`, productData, { headers });
      } else {
        await axios.post(`${BACKEND_URL}/api/admin/products`, productData, { headers });
      }
      
      setShowProductModal(false);
      setProductForm({ name: '', description: '', price: '', category_id: '', image_url: '', available: true });
      setEditingProduct(null);
      fetchProducts(selectedCategory?.id);
    } catch (error) {
      console.error('Error creating/updating product:', error);
      alert('Ürün kaydedilemedi!');
    }
  };

  const handleEditProduct = (product) => {
    setEditingProduct(product);
    setProductForm({
      name: product.name,
      description: product.description,
      price: product.price.toString(),
      category_id: product.category_id,
      image_url: product.image_url,
      available: product.available
    });
    setShowProductModal(true);
  };

  const handleDeleteProduct = async (productId) => {
    if (window.confirm('Bu ürünü silmek istediğinizden emin misiniz?')) {
      try {
        const headers = { Authorization: `Bearer ${authToken}` };
        await axios.delete(`${BACKEND_URL}/api/admin/products/${productId}`, { headers });
        fetchProducts(selectedCategory?.id);
      } catch (error) {
        console.error('Error deleting product:', error);
        alert('Ürün silinemedi!');
      }
    }
  };

  const resetProductForm = () => {
    setProductForm({ name: '', description: '', price: '', category_id: '', image_url: '', available: true });
    setEditingProduct(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-orange-50 to-red-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm shadow-lg border-b border-orange-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <Coffee className="h-8 w-8 text-orange-600" />
              <h1 className="text-2xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent">
                Cafe Sipariş Sistemi
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              {isAdmin ? (
                <Button onClick={handleLogout} variant="outline" className="bg-red-50 hover:bg-red-100 text-red-600 border-red-200">
                  Çıkış Yap
                </Button>
              ) : (
                <Button onClick={() => setShowAuthModal(true)} className="bg-orange-600 hover:bg-orange-700">
                  <LogIn className="h-4 w-4 mr-2" />
                  Admin Girişi
                </Button>
              )}
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs defaultValue="customer" className="w-full">
          <TabsList className="grid w-full grid-cols-2 mb-8 bg-white/50 backdrop-blur-sm">
            <TabsTrigger value="customer" className="flex items-center space-x-2">
              <ShoppingCart className="h-4 w-4" />
              <span>Müşteri Görünümü</span>
            </TabsTrigger>
            <TabsTrigger value="admin" disabled={!isAdmin} className="flex items-center space-x-2">
              <Settings className="h-4 w-4" />
              <span>Admin Paneli</span>
            </TabsTrigger>
          </TabsList>

          {/* Customer View */}
          <TabsContent value="customer" className="space-y-8">
            {/* Categories */}
            <div className="space-y-4">
              <h2 className="text-3xl font-bold text-gray-900">Kategoriler</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <Card 
                  className={`cursor-pointer transform transition-all duration-300 hover:scale-105 hover:shadow-xl border-2 ${
                    !selectedCategory ? 'border-orange-500 bg-orange-50' : 'border-gray-200 hover:border-orange-300'
                  }`}
                  onClick={() => {
                    setSelectedCategory(null);
                    fetchProducts();
                  }}
                >
                  <CardContent className="p-6 text-center">
                    <div className="text-4xl mb-3">🍽️</div>
                    <h3 className="font-semibold text-lg">Tüm Ürünler</h3>
                    <p className="text-sm text-gray-600 mt-2">Tüm kategorilerden ürünler</p>
                  </CardContent>
                </Card>
                {categories.map((category) => (
                  <Card 
                    key={category.id}
                    className={`cursor-pointer transform transition-all duration-300 hover:scale-105 hover:shadow-xl border-2 ${
                      selectedCategory?.id === category.id ? 'border-orange-500 bg-orange-50' : 'border-gray-200 hover:border-orange-300'
                    }`}
                    onClick={() => handleCategorySelect(category)}
                  >
                    <CardContent className="p-6 text-center">
                      <div className="text-4xl mb-3">
                        {category.name.includes('Sıcak') ? '☕' : 
                         category.name.includes('Soğuk') ? '🥤' :
                         category.name.includes('Tatlı') ? '🧁' : '🥪'}
                      </div>
                      <h3 className="font-semibold text-lg">{category.name}</h3>
                      <p className="text-sm text-gray-600 mt-2">{category.description}</p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            {/* Products */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-3xl font-bold text-gray-900">
                  {selectedCategory ? selectedCategory.name : 'Tüm Ürünler'}
                </h2>
                <Badge variant="secondary" className="text-sm">
                  {products.length} ürün
                </Badge>
              </div>
              
              {loading ? (
                <div className="flex justify-center items-center h-64">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600"></div>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                  {products.map((product) => (
                    <Card key={product.id} className="overflow-hidden transform transition-all duration-300 hover:scale-105 hover:shadow-xl">
                      <div className="aspect-square overflow-hidden">
                        <img 
                          src={product.image_url} 
                          alt={product.name}
                          className="w-full h-full object-cover transition-transform duration-300 hover:scale-110"
                        />
                      </div>
                      <CardContent className="p-4 space-y-3">
                        <div className="flex items-start justify-between">
                          <h3 className="font-semibold text-lg text-gray-900">{product.name}</h3>
                          <Badge className="bg-green-100 text-green-800 text-lg font-bold">
                            ₺{product.price}
                          </Badge>
                        </div>
                        <p className="text-gray-600 text-sm line-clamp-2">{product.description}</p>
                        <Button 
                          onClick={() => setSelectedProduct(product)}
                          className="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white font-semibold"
                        >
                          <Eye className="h-4 w-4 mr-2" />
                          Detay Gör
                        </Button>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </div>
          </TabsContent>

          {/* Admin Panel */}
          <TabsContent value="admin" className="space-y-8">
            <div className="flex items-center justify-between">
              <h2 className="text-3xl font-bold text-gray-900">Ürün Yönetimi</h2>
              <Button 
                onClick={() => {
                  resetProductForm();
                  setShowProductModal(true);
                }}
                className="bg-green-600 hover:bg-green-700"
              >
                <Plus className="h-4 w-4 mr-2" />
                Yeni Ürün Ekle
              </Button>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {products.map((product) => (
                <Card key={product.id} className="overflow-hidden">
                  <div className="aspect-square overflow-hidden">
                    <img 
                      src={product.image_url} 
                      alt={product.name}
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <CardContent className="p-4 space-y-3">
                    <div className="flex items-start justify-between">
                      <h3 className="font-semibold text-lg">{product.name}</h3>
                      <Badge className="bg-green-100 text-green-800">₺{product.price}</Badge>
                    </div>
                    <p className="text-gray-600 text-sm line-clamp-2">{product.description}</p>
                    <div className="flex space-x-2">
                      <Button 
                        onClick={() => handleEditProduct(product)}
                        size="sm" 
                        variant="outline"
                        className="flex-1"
                      >
                        <Edit className="h-4 w-4 mr-1" />
                        Düzenle
                      </Button>
                      <Button 
                        onClick={() => handleDeleteProduct(product.id)}
                        size="sm" 
                        variant="destructive"
                        className="flex-1"
                      >
                        <Trash2 className="h-4 w-4 mr-1" />
                        Sil
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </div>

      {/* Product Detail Modal */}
      <Dialog open={!!selectedProduct} onOpenChange={() => setSelectedProduct(null)}>
        <DialogContent className="max-w-2xl">
          {selectedProduct && (
            <>
              <DialogHeader>
                <DialogTitle className="text-2xl">{selectedProduct.name}</DialogTitle>
              </DialogHeader>
              <div className="space-y-6">
                <div className="aspect-video overflow-hidden rounded-lg">
                  <img 
                    src={selectedProduct.image_url} 
                    alt={selectedProduct.name}
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-3xl font-bold text-gray-900">{selectedProduct.name}</h3>
                    <Badge className="bg-green-100 text-green-800 text-xl font-bold px-4 py-2">
                      ₺{selectedProduct.price}
                    </Badge>
                  </div>
                  <p className="text-gray-600 text-lg">{selectedProduct.description}</p>
                  
                  {extras.length > 0 && (
                    <div className="space-y-3">
                      <h4 className="text-lg font-semibold text-gray-900">Ekstra Seçenekler</h4>
                      <div className="grid grid-cols-2 gap-3">
                        {extras.map((extra) => (
                          <div key={extra.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                            <span className="font-medium">{extra.name}</span>
                            <Badge variant="outline">+₺{extra.price}</Badge>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </>
          )}
        </DialogContent>
      </Dialog>

      {/* Product Form Modal */}
      <Dialog open={showProductModal} onOpenChange={setShowProductModal}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>{editingProduct ? 'Ürün Düzenle' : 'Yeni Ürün Ekle'}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleCreateProduct} className="space-y-4">
            <div>
              <Label htmlFor="name">Ürün Adı</Label>
              <Input
                id="name"
                value={productForm.name}
                onChange={(e) => setProductForm({...productForm, name: e.target.value})}
                required
              />
            </div>
            <div>
              <Label htmlFor="description">Açıklama</Label>
              <Textarea
                id="description"
                value={productForm.description}
                onChange={(e) => setProductForm({...productForm, description: e.target.value})}
                required
              />
            </div>
            <div>
              <Label htmlFor="price">Fiyat (₺)</Label>
              <Input
                id="price"
                type="number"
                step="0.01"
                value={productForm.price}
                onChange={(e) => setProductForm({...productForm, price: e.target.value})}
                required
              />
            </div>
            <div>
              <Label htmlFor="category">Kategori</Label>
              <Select value={productForm.category_id} onValueChange={(value) => setProductForm({...productForm, category_id: value})}>
                <SelectTrigger>
                  <SelectValue placeholder="Kategori seçin" />
                </SelectTrigger>
                <SelectContent>
                  {categories.map((category) => (
                    <SelectItem key={category.id} value={category.id}>
                      {category.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label htmlFor="image_url">Görsel URL</Label>
              <Input
                id="image_url"
                value={productForm.image_url}
                onChange={(e) => setProductForm({...productForm, image_url: e.target.value})}
                required
              />
            </div>
            <div className="flex space-x-3">
              <Button type="submit" className="flex-1 bg-green-600 hover:bg-green-700">
                {editingProduct ? 'Güncelle' : 'Kaydet'}
              </Button>
              <Button type="button" variant="outline" onClick={() => setShowProductModal(false)} className="flex-1">
                İptal
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Auth Modal */}
      <Dialog open={showAuthModal} onOpenChange={setShowAuthModal}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Admin Girişi</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <Label htmlFor="username">Kullanıcı Adı</Label>
              <Input
                id="username"
                value={authForm.username}
                onChange={(e) => setAuthForm({...authForm, username: e.target.value})}
                required
              />
            </div>
            <div>
              <Label htmlFor="password">Şifre</Label>
              <Input
                id="password"
                type="password"
                value={authForm.password}
                onChange={(e) => setAuthForm({...authForm, password: e.target.value})}
                required
              />
            </div>
            <div className="text-sm text-gray-600 bg-gray-50 p-3 rounded">
              <strong>Demo Bilgileri:</strong><br />
              Kullanıcı Adı: admin<br />
              Şifre: SecureCafe2024!
            </div>
            <div className="flex space-x-3">
              <Button type="submit" className="flex-1 bg-orange-600 hover:bg-orange-700">
                Giriş Yap
              </Button>
              <Button type="button" variant="outline" onClick={() => setShowAuthModal(false)} className="flex-1">
                İptal
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}

export default App;