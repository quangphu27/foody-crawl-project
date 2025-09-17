import { useState, useEffect, useRef } from 'react';
import { getStatusApiCrawlStatusGet, crawlguestApiCrawlCrawlguestPost, crawluserApiCrawlCrawluserPost, pauseApiCrawlPausePost, resumeApiCrawlResumePost, stopApiCrawlStopPost } from '../api/crawling/sdk.gen';
import { PauseIcon, PlayIcon, StopIcon } from '@heroicons/react/24/outline';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

interface CrawlStatus {
  status: 'idle' | 'running' | 'paused' | 'stopped';
  current_city: string;
  current_category: string;
  current_page: number;
  timestamp: number;
}

const statusColors = {
  idle: 'bg-gray-100 text-gray-800',
  running: 'bg-blue-100 text-blue-800',
  paused: 'bg-yellow-100 text-yellow-800',
  stopped: 'bg-red-100 text-red-800',
};

export default function CrawlManager() {
  const [tasks, setTasks] = useState<CrawlStatus>();
  const [loading, setLoading] = useState(true);
  const [logs, setLogs] = useState<string[]>([]);
  const [lastCrawlTime, setLastCrawlTime] = useState<string | null>(null);
  const [crawlType, setCrawlType] = useState<'guest' | 'user'>('guest');
  const logEndRef = useRef<HTMLDivElement>(null);
  const socketRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    loadTasks();
    connectWebSocket();
    return () => {
      if (socketRef.current) {
        socketRef.current.close();
      }
    };
  }, []);

  const connectWebSocket = () => {
    const socket = new WebSocket(`ws://${window.location.host}/api/crawl/ws/status`);

    socket.onopen = () => {
      console.log('WebSocket kết nối thành công');
      setLogs(prev => [...prev, 'Kết nối với máy chủ thành công, đang đợi dữ liệu...']);
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.message) {
          setLogs(prev => [...prev, data.message]);
        }
      } catch (e) {
        setLogs(prev => [...prev, event.data]);
      }
    };

    socket.onclose = () => {
      console.log('WebSocket đã ngắt kết nối');
      setLogs(prev => [...prev, 'Đã ngắt kết nối với máy chủ']);
      
      setTimeout(() => {
        if (socketRef.current?.readyState === WebSocket.CLOSED) {
          connectWebSocket();
        }
      }, 5000);
    };

    socket.onerror = (error) => {
      console.error('WebSocket error:', error);
      setLogs(prev => [...prev, 'Lỗi kết nối với máy chủ']);
    };

    socketRef.current = socket;
  };
  useEffect(() => {
    if (logEndRef.current) {
      logEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs]);

  const loadTasks = async (showLoading = true) => {
    if (showLoading) setLoading(true);
    try {
      const response = await getStatusApiCrawlStatusGet();

      if (response.data) {
        const statusData = response.data as CrawlStatus;
        setTasks(statusData);

        if (statusData.timestamp) {
          const date = new Date(statusData.timestamp * 1000);
          setLastCrawlTime(date.toISOString());
        }
      } else {
        setTasks(undefined);
      }
    } catch (error) {
      console.error('Error loading tasks:', error);
      setTasks(undefined);
    } finally {
      if (showLoading) setLoading(false);
    }
  };

  const handlePause = async () => {
    try {
      await pauseApiCrawlPausePost();
      toast.info('Đã tạm dừng task thành công');
      await loadTasks();
    } catch (error) {
      console.error('Error pausing task:', error);
      toast.error('Không thể tạm dừng task');
    }
  };

  const handleResume = async () => {
    try {
      await resumeApiCrawlResumePost();
      toast.success('Đã tiếp tục task thành công');
      await loadTasks();
    } catch (error) {
      console.error('Error resuming task:', error);
      toast.error('Không thể tiếp tục task');
    }
  };

  const handleStop = async () => {
    try {
      await stopApiCrawlStopPost();
      toast.warning('Đã dừng task thành công');
      await loadTasks();
    } catch (error) {
      console.error('Error stopping task:', error);
      toast.error('Không thể dừng task');
    }
  };

  const handleStart = async () => {
    try {
      if (crawlType === 'guest') {
        await crawlguestApiCrawlCrawlguestPost();
        toast.success('Đã bắt đầu crawl guest thành công');
      } else {
        await crawluserApiCrawlCrawluserPost();
        toast.success('Đã bắt đầu crawl user thành công');
      }
      await loadTasks();
      setLogs([])
    } catch (error) {
      console.error('Error starting task:', error);
      toast.error('Không thể bắt đầu task');
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString('vi-VN');
  };

  if (loading && tasks === undefined) {
    return <div className="p-4 text-center text-gray-500">Đang tải...</div>;
  }

  return (
    <div className="flex flex-col h-[calc(100vh-80px)]">
      <ToastContainer position="top-right" autoClose={3000} />
      <h1 className="text-xl font-semibold text-gray-900 mb-4">Quản lý Crawl</h1>

      <div className="flex-1 flex flex-col bg-white shadow rounded-lg overflow-hidden">
        <div className="p-4 border-b border-gray-200">
          <div className="flex flex-wrap gap-2 items-center justify-between">
            <div className="flex flex-wrap gap-2">
              <button
                onClick={
                  ['running', 'paused', 'resumed'].includes(tasks?.status ?? '')
                    ? handleStop
                    : handleStart
                }
                className="inline-flex items-center px-3 py-1.5 border border-gray-300 text-sm rounded-md text-gray-700 bg-white hover:bg-gray-50"
                disabled={loading || tasks === undefined }
              >
                {['running', 'paused', 'resumed'].includes(tasks?.status ?? '') ? (
                  <>
                    <StopIcon className="h-4 w-4 mr-1" />
                    <p className='text-red-500'>Dừng</p>
                  </>
                ) : (
                  <>
                    <PlayIcon className="h-4 w-4 mr-1" />
                    <p className='text-green-500'>Bắt đầu</p>
                  </>
                )}
              </button>
              <button
                onClick={tasks?.status === 'paused' ? handleResume : handlePause}
                className="inline-flex items-center px-3 py-1.5 border border-gray-300 text-sm rounded-md text-gray-700 bg-white hover:bg-gray-50"
                disabled={loading || tasks === undefined || (tasks.status !== 'running' && tasks.status !== 'paused')}
              >
                {tasks?.status === 'paused' ? (
                  <>
                    <PlayIcon className="h-4 w-4 mr-1" />
                    Tiếp tục
                  </>
                ) : (
                  <>
                    <PauseIcon className="h-4 w-4 mr-1" />
                    Tạm dừng
                  </>
                )}
              </button>
              {/* <button
                onClick={() => loadTasks()}
                className="inline-flex items-center px-3 py-1.5 border border-gray-300 text-sm rounded-md text-gray-700 bg-white hover:bg-gray-50"
              >
                Làm mới dữ liệu
              </button> */}
            </div>
            <select 
              className='px-3 py-1.5 border border-gray-300 text-sm rounded-md text-gray-700 bg-white min-w-32'
              value={crawlType}
              onChange={(e) => setCrawlType(e.target.value as 'guest' | 'user')}
            >
              <option value="guest">Crawl Guest</option>
              <option value="user">Crawl User</option>
            </select>
          </div>
          {tasks !== undefined && (
            <div className="mt-3 flex flex-wrap items-center justify-between">
              <div className="flex items-center">
                <span className="mr-2">Trạng thái:</span>
                <span className={`px-2 py-1 inline-flex text-xs leading-4 font-medium rounded-full ${statusColors[tasks.status]}`}>
                  <span className="ml-1">
                    {tasks.status === 'idle' && 'Đang rãnh'}
                    {tasks.status === 'running' && 'Đang chạy'}
                    {tasks.status === 'paused' && 'Tạm dừng'}
                    {tasks.status === 'stopped' && 'Đã dừng'}
                  </span>
                </span>
              </div>
              {lastCrawlTime && (
                <div className="text-sm text-gray-500">
                  Cập nhật: {formatDate(lastCrawlTime)}
                </div>
              )}
            </div>
          )}

          {tasks !== undefined && (
            <div className="mt-3 grid grid-cols-1 md:grid-cols-3 gap-2 text-sm">
              <div>
                <span className="text-gray-500">Thành phố:</span>{' '}
                <span className="font-medium">{tasks.current_city || 'N/A'}</span>
              </div>
              <div>
                <span className="text-gray-500">Danh mục:</span>{' '}
                <span className="font-medium">{tasks.current_category || 'N/A'}</span>
              </div>
              <div>
                <span className="text-gray-500">Trang:</span>{' '}
                <span className="font-medium">{tasks.current_page || 'N/A'}</span>
              </div>
            </div>
          )}

        </div>

        {/* Log section - chiếm toàn bộ không gian còn lại */}
        <div className="flex-1 flex flex-col p-4 pb-2 overflow-hidden">
          <h3 className="text-sm font-medium text-gray-700 mb-2">Log thời gian thực</h3>
          <div className="h-[400px] bg-black rounded-md p-2 mb-1 relative">
            <div className="absolute inset-0 overflow-y-auto font-mono text-xs text-white p-2">
              {logs.length === 0 ? (
                <div className="text-gray-500 italic p-2">Chưa có log nào</div>
              ) : (
                logs.map((log, index) => (
                  <div key={index} className="px-2 py-0.5">
                    <span className="text-gray-400">[{index + 1}]</span> {log}
                  </div>
                ))
              )}
              <div ref={logEndRef} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
} 
