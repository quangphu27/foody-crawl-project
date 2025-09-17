import { useState, useEffect } from 'react';
import { ChartBarIcon, ShoppingBagIcon } from '@heroicons/react/24/outline';
import { Link } from 'react-router-dom';
import { searchStoresApiV1StoresSearchGet, readCitiesApiV1CitiesGet } from '../api/database/sdk.gen';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

export default function Dashboard() {
  const [storeCount, setStoreCount] = useState(0);
  const [cityCount, setCityCount] = useState(0);
  const [loading, setLoading] = useState(true);

  const getStoreCount = async () => {
    try {
      setLoading(true);
      const storeData = await searchStoresApiV1StoresSearchGet();
      if (storeData.data) {
        setStoreCount(storeData.data.pagination.total);
      }

    } catch (error) {
      toast.error('Lỗi khi lấy dữ liệu store');
    } finally {
      setLoading(false);
    }
  };

  const getCityCount = async () => {
    try {
      const cityData = await readCitiesApiV1CitiesGet();
      if (cityData.data) {
        setCityCount(cityData.data.pagination.total);
      }
    } catch (error) {
      toast.error('Lỗi khi lấy city');
    } finally {
      setLoading(false);
    }
  };
  useEffect(() => {
    getStoreCount();
    getCityCount();
  }, []);

  return (
    <div>
      <div className="mb-6">
        <ToastContainer position="top-right" autoClose={3000} />
        <h1 className="text-2xl font-semibold text-gray-900">Dashboard</h1>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-2">
        <div className="overflow-hidden rounded-lg bg-white shadow">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <ShoppingBagIcon className="h-6 w-6 text-primary-500" aria-hidden="true" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Tổng số tỉnh thành</dt>
                  <dd>
                    {loading ? (
                      <div className="animate-pulse h-6 w-12 bg-gray-200 rounded"></div>
                    ) : (
                      <div className="text-lg font-medium text-gray-900">{cityCount}</div>
                    )}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="overflow-hidden rounded-lg bg-white shadow">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <ChartBarIcon className="h-6 w-6 text-primary-500" aria-hidden="true" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Tổng số store</dt>
                  <dd>
                    {loading ? (
                      <div className="animate-pulse h-6 w-12 bg-gray-200 rounded"></div>
                    ) : (
                      <div className="text-lg font-medium text-gray-900">{storeCount}</div>
                    )}
                  </dd>
                </dl>
              </div>
            </div>
          </div>
          <div className="bg-gray-50 px-5 py-3">
            <div className="text-sm">
              <Link to="/stores" className="font-medium text-primary-600 hover:text-primary-500">
                Xem chi tiết
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
} 