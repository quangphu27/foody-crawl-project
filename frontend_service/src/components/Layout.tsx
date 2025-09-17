import { Fragment, useState, useEffect, useRef } from 'react'
import { Dialog, Transition } from '@headlessui/react'
import { Bars3Icon, XMarkIcon, HomeIcon, ServerIcon, ComputerDesktopIcon, ClockIcon } from '@heroicons/react/24/outline'
import { Link, Outlet, useLocation } from 'react-router-dom'
import { getScheduleApiCrawlScheduleGet, updateScheduleTimeApiCrawlUpdateScheduleTimePost } from '../api/crawling/sdk.gen'

interface ScheduleData {
  next_crawl: string;
  time_left_human: string;
}

const navigation = [
  { name: 'Dashboard', href: '/', icon: HomeIcon },
  { name: 'Quản lý Store', href: '/stores', icon: ServerIcon },
  { name: 'Quản lý Crawl', href: '/crawl', icon: ComputerDesktopIcon },
]

export default function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()
  const [schedule, setSchedule] = useState<ScheduleData | null>(null)
  const [timeLeft, setTimeLeft] = useState<string>("")
  const [isEditing, setIsEditing] = useState(false)
  const [timeInput, setTimeInput] = useState("00:00:00")
  const [isUpdating, setIsUpdating] = useState(false)
  const isEditingRef = useRef(false)

  useEffect(() => {
    isEditingRef.current = isEditing;
  }, [isEditing]);

  const fetchSchedule = async () => {
    try {
      const response = await getScheduleApiCrawlScheduleGet();
      if (response.data) {
        const scheduleData = response.data as ScheduleData;
        setSchedule(scheduleData);
        if (!isEditingRef.current) {
          setTimeLeft(scheduleData.time_left_human);
        }
      }
    } catch (error) {
      console.error("Error fetching schedule:", error);
    }
  };

  useEffect(() => {
    fetchSchedule();
  }, []);

  // Parse time_left_human (e.g., "5:37:40") to seconds for countdown
  const parseTimeToSeconds = (time: string): number => {
    const [hours, minutes, seconds] = time.split(':').map(Number);
    return hours * 3600 + minutes * 60 + seconds;
  };

  // Convert seconds back to HH:mm:ss format
  const formatSecondsToTime = (totalSeconds: number): string => {
    const hours = Math.floor(totalSeconds / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const seconds = totalSeconds % 60;
    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  };

  useEffect(() => {
    if (!schedule || isEditingRef.current) return;

    let secondsLeft = parseTimeToSeconds(timeLeft || schedule.time_left_human);

    const interval = setInterval(() => {
      if (secondsLeft <= 0) {
        setTimeLeft("00:00:00");
        // No fetchSchedule() here to respect "fetch only on first render"
      } else {
        secondsLeft -= 1;
        setTimeLeft(formatSecondsToTime(secondsLeft));
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [schedule, timeLeft]);

  const toggleEditing = () => {
    const newEditingState = !isEditing;
    setIsEditing(newEditingState);
    
    if (newEditingState && schedule?.next_crawl) {
      const date = new Date(schedule.next_crawl);
      const timeStr = [date.getHours(), date.getMinutes(), date.getSeconds()]
        .map(n => n.toString().padStart(2, '0')).join(':');
      setTimeInput(timeStr);
    }
  };
  
  const handleTimeUpdate = async () => {
    setIsUpdating(true);
    await updateScheduleTimeApiCrawlUpdateScheduleTimePost({ body: { time: timeInput } });
    setIsEditing(false);
    await fetchSchedule();
    setIsUpdating(false);
  };

  const renderNavLinks = (className = "") => (
    <ul className={`-mx-2 space-y-1 ${className}`}>
      {navigation.map((item) => (
        <li key={item.name}>
          <Link
            to={item.href}
            className={`group flex gap-x-3 rounded-md p-2 text-sm font-semibold leading-6
              ${location.pathname === item.href 
                ? 'bg-primary-700 text-white' 
                : 'text-primary-100 hover:bg-primary-500 hover:text-white'}`}
          >
            <item.icon className="h-6 w-6 shrink-0" aria-hidden="true" />
            {item.name}
          </Link>
        </li>
      ))}
    </ul>
  );

  const CountdownTimer = () => (
    <div className="px-2 py-3 mb-2 rounded-md bg-primary-700 shadow-sm">
      <div className="flex items-center gap-x-2 text-primary-100 mb-1">
        <ClockIcon className="h-5 w-5" aria-hidden="true" />
        <span className="text-xs font-medium">Crawl tiếp theo:</span>
        <button onClick={toggleEditing} className="ml-auto text-xs text-primary-200 hover:text-white">
          {isEditing ? "Hủy" : "Sửa"}
        </button>
      </div>
      
      {isEditing ? (
        <div className="flex items-center">
          <input
            type="text"
            value={timeInput}
            onChange={(e) => setTimeInput(e.target.value)}
            placeholder="00:00:00"
            className="bg-primary-600 text-white border border-primary-500 rounded px-2 py-1 text-lg font-mono w-full"
            pattern="\d{2}:\d{2}:\d{2}"
          />
          <button 
            onClick={handleTimeUpdate} 
            disabled={isUpdating}
            className="ml-2 bg-primary-500 hover:bg-primary-400 disabled:opacity-50 text-white px-2 py-1 rounded text-sm"
          >
            {isUpdating ? "..." : "OK"}
          </button>
        </div>
      ) : (
        <>
          <div className="font-mono text-white text-lg font-semibold">
            {timeLeft || "--:--:--"}
          </div>
          {schedule?.next_crawl && (
            <div className="mt-1 text-xs text-primary-200">
              {new Date(schedule.next_crawl).toLocaleString('vi-VN')}
            </div>
          )}
        </>
      )}
    </div>
  );

  return (
    <>
      {/* Mobile sidebar */}
      <Transition.Root show={sidebarOpen} as={Fragment}>
        <Dialog as="div" className="relative z-50 lg:hidden" onClose={setSidebarOpen}>
          <Transition.Child as={Fragment} enter="ease-in-out duration-300" enterFrom="opacity-0" enterTo="opacity-100" leave="ease-in-out duration-300" leaveFrom="opacity-100" leaveTo="opacity-0">
            <div className="fixed inset-0 bg-gray-900/80" />
          </Transition.Child>

          <div className="fixed inset-0 flex">
            <Transition.Child as={Fragment} enter="transform transition ease-in-out duration-300" enterFrom="-translate-x-full" enterTo="translate-x-0" leave="transform transition ease-in-out duration-300" leaveFrom="translate-x-0" leaveTo="-translate-x-full">
              <Dialog.Panel className="relative mr-16 flex w-full max-w-xs flex-1">
                <div className="absolute right-0 top-0 flex w-16 justify-center pt-5">
                  <button type="button" className="-m-2.5 p-2.5" onClick={() => setSidebarOpen(false)}>
                    <XMarkIcon className="h-6 w-6 text-white" aria-hidden="true" />
                  </button>
                </div>
                
                <div className="flex grow flex-col gap-y-5 overflow-y-auto bg-primary-600 px-6 pb-2">
                  <div className="flex h-16 shrink-0 items-center">
                    <h1 className="text-2xl font-bold text-white">Foody</h1>
                  </div>
                  <CountdownTimer />
                  <nav className="flex flex-1 flex-col">
                    {renderNavLinks()}
                  </nav>
                </div>
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </Dialog>
      </Transition.Root>

      {/* Desktop sidebar */}
      <div className="hidden lg:fixed lg:inset-y-0 lg:z-50 lg:flex lg:w-72 lg:flex-col">
        <div className="flex grow flex-col gap-y-5 overflow-y-auto bg-primary-600 px-6">
          <div className="flex h-16 shrink-0 items-center">
            <h1 className="text-2xl font-bold text-white">Foody</h1>
          </div>
          <CountdownTimer />
          <nav className="flex flex-1 flex-col">{renderNavLinks()}</nav>
        </div>
      </div>

      {/* Mobile header */}
      <div className="sticky top-0 z-40 flex items-center gap-x-6 bg-primary-600 px-4 py-4 shadow-sm sm:px-6 lg:hidden">
        <button type="button" className="-m-2.5 p-2.5 text-primary-100" onClick={() => setSidebarOpen(true)}>
          <Bars3Icon className="h-6 w-6" aria-hidden="true" />
        </button>
        <div className="text-sm font-semibold leading-6 text-white">Foody</div>
      </div>

      {/* Main content */}
      <main className="lg:pl-72">
        <div className="px-4 sm:px-6 lg:px-8 py-6">
          <Outlet />
        </div>
      </main>
    </>
  )
}