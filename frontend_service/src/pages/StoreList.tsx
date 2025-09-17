import { useState, useEffect, Fragment } from 'react';
import { searchStoresApiV1StoresSearchGet, readCategoriesApiV1CategoriesGet, readCitiesApiV1CitiesGet } from '../api/database/sdk.gen';
import type { SearchStoresApiV1StoresSearchGetResponse, ReadCategoriesApiV1CategoriesGetResponse, CategoryRead, StoreRead, ReadCitiesApiV1CitiesGetResponse, CityRead } from '../api/database/types.gen';
import { MagnifyingGlassIcon, ArrowUpIcon, ArrowDownIcon, StarIcon, ChatBubbleLeftIcon, CameraIcon, XMarkIcon } from '@heroicons/react/24/outline';

interface Store {
  IdStore: number;
  Name: string;
  Address?: string | null;
  Phone?: string | null;
  TotalReview?: number;
  AvgRating?: number;
  Status?: string | null;
  PictureCount?: number;
  IDCity?: number;
  IDCate?: number;
  Latitude?: number;
  Longitude?: number;
  TotalView?: number;
  TotalCheckins?: number;
  TotalFavourite?: number;
  UpdatedAt?: string | Date;
}

interface MapModalProps {
  isOpen: boolean;
  onClose: () => void;
  store: Store | null;
}

const MapModal = ({ isOpen, onClose, store }: MapModalProps ) => {
  if (!isOpen || !store) return null;
  
  const mapUrl = store.Latitude && store.Longitude 
    ? `https://www.openstreetmap.org/export/embed.html?bbox=${store.Longitude - 0.01}%2C${store.Latitude - 0.01}%2C${store.Longitude + 0.01}%2C${store.Latitude + 0.01}&layer=mapnik&marker=${store.Latitude}%2C${store.Longitude}`
    : '';
  
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-40 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] flex flex-col">
        <div className="flex justify-between items-center border-b p-4">
          <h3 className="text-lg font-medium">{store.Name}</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-500">
            <XMarkIcon className="h-6 w-6" />
          </button>
        </div>
        <div className="p-4 flex-grow overflow-auto">
          <p className="mb-2 text-sm text-gray-600">{store.Address}</p>
          {(!store.Latitude || !store.Longitude) ? (
            <div className="bg-gray-100 rounded-lg p-8 text-center text-gray-500">
              Không có dữ liệu vị trí cho cửa hàng này
            </div>
          ) : (
            <div className="aspect-[4/3] w-full">
              <iframe
                title={`Vị trí của ${store.Name}`}
                className="w-full h-full border-none rounded"
                src={mapUrl}
                allowFullScreen
              />
            </div>
          )}
        </div>
        <div className="border-t p-4">
          <div className="flex justify-end space-x-2">
            <button
              onClick={onClose}
              className="px-4 py-2 bg-gray-200 hover:bg-gray-300 rounded text-gray-800"
            >
              Đóng
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default function StoreList() {
  const [stores, setStores] = useState<Store[]>([]);
  const [categories, setCategories] = useState<CategoryRead[]>([]);
  const [cities, setCities] = useState<CityRead[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [city, setCity] = useState('');
  const [category, setCategory] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const [selectedStore, setSelectedStore] = useState<Store | null>(null);
  const [isMapModalOpen, setIsMapModalOpen] = useState(false);
  const pageSize = 100;

  useEffect(() => {
    loadCategories();
    loadCities();
  }, []);

  useEffect(() => {
    loadStores();
  }, [currentPage]);
  const loadCategories = async () => {
    try {
      const { data } = await readCategoriesApiV1CategoriesGet() as { data: ReadCategoriesApiV1CategoriesGetResponse };
      if (data && data.items) {
        setCategories(data.items);
      } else {
        setCategories([]);
      }
    } catch (error) {
      console.error('Error loading categories:', error);
      setCategories([]);
    }
  };

  const loadCities = async () => {
    try {
      const { data } = await readCitiesApiV1CitiesGet() as { data: ReadCitiesApiV1CitiesGetResponse };
      if (data && data.items) {
        setCities(data.items);
      } else {
        setCities([]);
      }
    } catch (error) {
      console.error('Error loading cities:', error);
      setCities([]);
    }
  };

  const loadStores = async (searchTerm = search, cityTerm = city, categoryTerm = category) => {
    setLoading(true);
    try {
      const params: any = {
        page: currentPage,
        size: pageSize,
      };
      
      if (searchTerm) {
        params.name = searchTerm;
      }
      if (cityTerm) {
        params.city_id = parseInt(cityTerm);
      }
      if (categoryTerm) {
        params.category_id = parseInt(categoryTerm);
      }
      
      const { data } = await searchStoresApiV1StoresSearchGet({
        query: params
      }) as { data: SearchStoresApiV1StoresSearchGetResponse };
      
      if (data) {
        // Chuyển đổi dữ liệu từ SDK về kiểu Store
        const storeData: Store[] = (data.items || []).map((item: StoreRead) => ({
          IdStore: item.IdStore,
          Name: item.Name,
          Address: item.Address || undefined,
          Phone: item.Phone || undefined,
          TotalReview: item.TotalReview || undefined,
          AvgRating: item.AvgRating || undefined,
          Status: item.Status || undefined,
          IDCity: item.IDCity || undefined,
          IDCate: item.IDCate || undefined,
          Latitude: item.Latitude || undefined,
          Longitude: item.Longitude || undefined,
          PictureCount: item.PictureCount || undefined,
          TotalView: item.TotalView || undefined,
          TotalCheckins: item.TotalCheckins || undefined,
          TotalFavourite: item.TotalFavourite || undefined, 
          UpdatedAt: item.UpdatedAt || undefined
        }));
        
        setStores(storeData);
        setTotalPages(data.pagination?.total_pages || 1);
        setTotalItems(data.pagination?.total || 0);
      } else {
        setStores([]);
        setTotalPages(1);
        setTotalItems(0);
      }
    } catch (error) {
      console.error('Error loading stores:', error);
      setStores([]);
      setTotalPages(1);
      setTotalItems(0);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setCurrentPage(1);
    loadStores(search, city, category);
  };

  const handlePageChange = (page: number) => {
    setCurrentPage(page);
  };

  const openMapModal = (store: Store) => {
    setSelectedStore(store);
    setIsMapModalOpen(true);
  };

  return (
    <div>
      <div className="sm:flex sm:items-center">
        <div className="sm:flex-auto">
          <h1 className="text-2xl font-semibold text-gray-900">Danh sách cửa hàng</h1>
         
        </div>
      </div>

      {/* Search form */}
      <div className="mt-6 mb-6">
        <form onSubmit={handleSearch} className="flex flex-col md:flex-row gap-2">
          <div className="relative flex-grow">
            <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
              <MagnifyingGlassIcon className="h-5 w-5 text-gray-400" aria-hidden="true" />
            </div>
            <input
              type="text"
              className="block w-full rounded-md border-0 py-2 pl-10 text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-primary-600 sm:text-sm sm:leading-6"
              placeholder="Tìm kiếm cửa hàng..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          
          <div className="w-full md:w-48">
            <select
              className="block w-full rounded-md border-0 py-2 text-gray-900 ring-1 ring-inset ring-gray-300 focus:ring-2 focus:ring-inset focus:ring-primary-600 sm:text-sm sm:leading-6"
              value={city}
              onChange={(e) => setCity(e.target.value)}
            >
              <option value="">Tất cả thành phố</option>
              {cities.map((cityItem) => (
                <option key={cityItem.IDCity} value={cityItem.IDCity.toString()}>
                  {cityItem.Name}
                </option>
              ))}
            </select>
          </div>
          
          <div className="w-full md:w-48">
            <select
              className="block w-full rounded-md border-0 py-2 text-gray-900 ring-1 ring-inset ring-gray-300 focus:ring-2 focus:ring-inset focus:ring-primary-600 sm:text-sm sm:leading-6"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
            >
              <option value="">Tất cả danh mục</option>
              {categories.map((cat) => (
                <option key={cat.IDCate} value={cat.IDCate.toString()}>
                  {cat.NameCate}
                </option>
              ))}
            </select>
          </div>
          
          <button
            type="submit"
            className="rounded-md bg-primary-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-primary-500"
          >
            Tìm kiếm
          </button>
        </form>
      </div>

      {/* Store list */}
      <div className="mt-8">
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, index) => (
              <div key={`skeleton-${index}`} className="bg-white shadow rounded-lg overflow-hidden p-4">
                <div className="h-4 w-3/4 bg-gray-200 rounded animate-pulse mb-2"></div>
                <div className="h-3 w-full bg-gray-200 rounded animate-pulse mb-3"></div>
                <div className="flex justify-between items-center">
                  <div className="flex space-x-2">
                    <div className="h-4 w-6 bg-gray-200 rounded animate-pulse"></div>
                    <div className="h-4 w-6 bg-gray-200 rounded animate-pulse"></div>
                    <div className="h-4 w-6 bg-gray-200 rounded animate-pulse"></div>
                  </div>
                  <div className="h-4 w-8 bg-gray-200 rounded animate-pulse"></div>
                </div>
              </div>
            ))}
          </div>
        ) : stores.length === 0 ? (
          <div className="text-center py-10 bg-white shadow rounded-lg">
            <p className="text-gray-500">Không tìm thấy cửa hàng nào</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {stores.map((store) => (
              <div key={store.IdStore} className="bg-white shadow rounded-lg overflow-hidden">
                <div className="p-4">
                  <div className="mb-2">
                    <div onClick={() => openMapModal(store)} className="text-lg font-semibold text-gray-900 hover:text-primary-600 cursor-pointer">
                      {store.Name}
                    </div>
                  </div>
                  <p className="text-sm text-gray-500 truncate">{store.Address || 'Địa chỉ không có sẵn'}</p>
                  <div className="mt-2 flex items-center space-x-3 text-sm text-gray-500">
                    <div className="flex items-center">
                      <ChatBubbleLeftIcon className="h-4 w-4 mr-1" />
                      <span>{store.TotalReview || 0}</span>
                    </div>
                    <div className="flex items-center">
                      <StarIcon className="h-4 w-4 text-yellow-400 mr-1" />
                      <span>{store.AvgRating || 'N/A'}</span>
                    </div>
                    <div className="flex items-center">
                      <CameraIcon className="h-4 w-4 mr-1" />
                      <span>{store.PictureCount || 0}</span>
                    </div>
                  </div>
                  {store.UpdatedAt && (
                    <div className="mt-2 text-xs text-gray-400">
                      Cập nhật: {new Date(store.UpdatedAt).toLocaleDateString('vi-VN')} {new Date(store.UpdatedAt).toLocaleTimeString('vi-VN')}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Pagination */}
      <div className="mt-6 flex items-center justify-between border-t border-gray-200 bg-white px-4 py-3 sm:px-6">
        <div className="flex flex-1 justify-between sm:hidden">
          <button
            onClick={() => handlePageChange(Math.max(1, currentPage - 1))}
            disabled={currentPage === 1}
            className={`relative inline-flex items-center rounded-md px-4 py-2 text-sm font-medium ${
              currentPage === 1 
                ? 'text-gray-400 cursor-not-allowed' 
                : 'text-primary-700 hover:bg-gray-50'
            }`}
          >
            Trang trước
          </button>
          <button
            onClick={() => handlePageChange(Math.min(totalPages, currentPage + 1))}
            disabled={currentPage === totalPages}
            className={`relative ml-3 inline-flex items-center rounded-md px-4 py-2 text-sm font-medium ${
              currentPage === totalPages 
                ? 'text-gray-400 cursor-not-allowed' 
                : 'text-primary-700 hover:bg-gray-50'
            }`}
          >
            Trang sau
          </button>
        </div>
        <div className="hidden sm:flex sm:flex-1 sm:items-center sm:justify-between">
          <div>
            <p className="text-sm text-gray-700">
              Hiển thị <span className="font-medium">{stores.length ? (currentPage - 1) * pageSize + 1 : 0}</span> đến{' '}
              <span className="font-medium">{Math.min(currentPage * pageSize, totalItems)}</span> trong tổng số{' '}
              <span className="font-medium">{totalItems}</span> kết quả
            </p>
          </div>
          <div>
            <nav className="isolate inline-flex -space-x-px rounded-md shadow-sm" aria-label="Pagination">
              <button
                onClick={() => handlePageChange(Math.max(1, currentPage - 1))}
                disabled={currentPage === 1}
                className={`relative inline-flex items-center rounded-l-md px-2 py-2 ${
                  currentPage === 1 
                    ? 'text-gray-300 cursor-not-allowed' 
                    : 'text-gray-500 hover:bg-gray-50'
                }`}
              >
                <span className="sr-only">Trang trước</span>
                <ArrowUpIcon className="h-5 w-5 rotate-90" aria-hidden="true" />
              </button>
              {Array.from({ length: totalPages })
                .map((_, i) => i + 1)
                .filter(p => p === 1 || p === totalPages || Math.abs(p - currentPage) <= 1)
                .map((page, i, array) => (
                  <Fragment key={page}>
                    {i > 0 && array[i - 1] !== page - 1 && (
                      <span className="relative inline-flex items-center px-4 py-2 text-sm font-semibold text-gray-700">
                        ...
                      </span>
                    )}
                    <button
                      onClick={() => handlePageChange(page)}
                      className={`relative inline-flex items-center px-4 py-2 text-sm font-semibold ${
                        page === currentPage
                          ? 'z-10 bg-primary-50 border-primary-500 text-primary-600'
                          : 'text-gray-500 hover:bg-gray-50'
                      }`}
                    >
                      {page}
                    </button>
                  </Fragment>
                ))}
              <button
                onClick={() => handlePageChange(Math.min(totalPages, currentPage + 1))}
                disabled={currentPage === totalPages || totalPages === 0}
                className={`relative inline-flex items-center rounded-r-md px-2 py-2 ${
                  currentPage === totalPages || totalPages === 0
                    ? 'text-gray-300 cursor-not-allowed' 
                    : 'text-gray-500 hover:bg-gray-50'
                }`}
              >
                <span className="sr-only">Trang sau</span>
                <ArrowDownIcon className="h-5 w-5 rotate-90" aria-hidden="true" />
              </button>
            </nav>
          </div>
        </div>
      </div>

      {/* Map Modal */}
      <MapModal
        isOpen={isMapModalOpen}
        onClose={() => setIsMapModalOpen(false)}
        store={selectedStore}
      />
    </div>
  );
} 