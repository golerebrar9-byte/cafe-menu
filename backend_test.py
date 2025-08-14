import requests
import sys
import json
from datetime import datetime

class CafeAPITester:
    def __init__(self, base_url="https://menu-master-37.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_product_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
                    else:
                        print(f"   Response keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Not a dict'}")
                except:
                    print(f"   Response: {response.text[:100]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")

            return success, response.json() if response.text and response.status_code < 500 else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_public_endpoints(self):
        """Test all public endpoints"""
        print("\n" + "="*50)
        print("TESTING PUBLIC ENDPOINTS")
        print("="*50)
        
        # Test categories endpoint
        success, categories = self.run_test(
            "Get Categories",
            "GET",
            "api/categories",
            200
        )
        
        if success and categories:
            print(f"   Found {len(categories)} categories")
            for cat in categories[:2]:  # Show first 2
                print(f"   - {cat.get('name', 'Unknown')}: {cat.get('description', 'No description')}")
        
        # Test products endpoint
        success, products = self.run_test(
            "Get All Products",
            "GET",
            "api/products",
            200
        )
        
        if success and products:
            print(f"   Found {len(products)} products")
            for prod in products[:3]:  # Show first 3
                print(f"   - {prod.get('name', 'Unknown')}: ₺{prod.get('price', 0)}")
        
        # Test products with category filter
        if success and categories:
            category_id = categories[0]['id']
            success, filtered_products = self.run_test(
                "Get Products by Category",
                "GET",
                f"api/products?category_id={category_id}",
                200
            )
            if success:
                print(f"   Filtered products: {len(filtered_products)} items")
        
        # Test extras endpoint
        success, extras = self.run_test(
            "Get Extras",
            "GET",
            "api/extras",
            200
        )
        
        if success and extras:
            print(f"   Found {len(extras)} extras")
            for extra in extras[:2]:  # Show first 2
                print(f"   - {extra.get('name', 'Unknown')}: +₺{extra.get('price', 0)}")

    def test_authentication(self):
        """Test authentication endpoints"""
        print("\n" + "="*50)
        print("TESTING AUTHENTICATION")
        print("="*50)
        
        # Test login with correct credentials
        success, response = self.run_test(
            "Admin Login (Correct Credentials)",
            "POST",
            "api/auth/login",
            200,
            data={"username": "admin", "password": "SecureCafe2024!"}
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   Token received: {self.token[:20]}...")
            return True
        
        # Test login with wrong credentials
        self.run_test(
            "Admin Login (Wrong Credentials)",
            "POST",
            "api/auth/login",
            401,
            data={"username": "admin", "password": "wrongpassword"}
        )
        
        return False

    def test_admin_endpoints(self):
        """Test protected admin endpoints"""
        if not self.token:
            print("\n❌ Skipping admin tests - no auth token")
            return
            
        print("\n" + "="*50)
        print("TESTING ADMIN ENDPOINTS")
        print("="*50)
        
        headers = {'Authorization': f'Bearer {self.token}'}
        
        # Test get all products (admin view)
        success, admin_products = self.run_test(
            "Get All Products (Admin)",
            "GET",
            "api/admin/products",
            200,
            headers=headers
        )
        
        # Test create product
        new_product_data = {
            "name": "Test Ürünü",
            "description": "Bu bir test ürünüdür",
            "price": 25.50,
            "category_id": "test-category-id",  # We'll use a real category ID
            "image_url": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085",
            "available": True
        }
        
        # Get a real category ID first
        if admin_products:
            real_category_id = admin_products[0].get('category_id')
            if real_category_id:
                new_product_data['category_id'] = real_category_id
        
        success, created_product = self.run_test(
            "Create New Product",
            "POST",
            "api/admin/products",
            200,
            data=new_product_data,
            headers=headers
        )
        
        if success and created_product:
            self.created_product_id = created_product.get('id')
            print(f"   Created product ID: {self.created_product_id}")
            
            # Test update product
            update_data = {
                **new_product_data,
                "name": "Test Ürünü (Güncellenmiş)",
                "price": 30.00
            }
            
            success, updated_product = self.run_test(
                "Update Product",
                "PUT",
                f"api/admin/products/{self.created_product_id}",
                200,
                data=update_data,
                headers=headers
            )
            
            # Test delete product
            success, delete_response = self.run_test(
                "Delete Product",
                "DELETE",
                f"api/admin/products/{self.created_product_id}",
                200,
                headers=headers
            )
        
        # Test unauthorized access (without token)
        self.run_test(
            "Admin Endpoint Without Token",
            "GET",
            "api/admin/products",
            401
        )

    def test_individual_product(self):
        """Test individual product endpoint"""
        print("\n" + "="*50)
        print("TESTING INDIVIDUAL PRODUCT")
        print("="*50)
        
        # First get a product ID
        success, products = self.run_test(
            "Get Products for Individual Test",
            "GET",
            "api/products",
            200
        )
        
        if success and products:
            product_id = products[0]['id']
            success, product = self.run_test(
                "Get Individual Product",
                "GET",
                f"api/products/{product_id}",
                200
            )
            
            if success:
                print(f"   Product: {product.get('name', 'Unknown')}")
                print(f"   Extras included: {len(product.get('extras', []))}")
        
        # Test non-existent product
        self.run_test(
            "Get Non-existent Product",
            "GET",
            "api/products/non-existent-id",
            404
        )

def main():
    print("🚀 Starting Turkish Café API Testing")
    print("="*60)
    
    tester = CafeAPITester()
    
    # Run all tests
    tester.test_public_endpoints()
    
    if tester.test_authentication():
        tester.test_admin_endpoints()
    
    tester.test_individual_product()
    
    # Print final results
    print("\n" + "="*60)
    print("📊 FINAL TEST RESULTS")
    print("="*60)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("\n🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        print(f"\n⚠️  {tester.tests_run - tester.tests_passed} test(s) failed. Check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())