import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import service from '../services/requestbin_service';

import Options from './Options';
import Request from './Request';

import clipboardIcon from '../assets/clipboard.svg';
import checkboxIcon from '../assets/checkbox.svg';
import type { BinUrl, RequestData } from '../types';
import { API_BASE_URL } from '../config/env';

const baseUrl = API_BASE_URL;

interface BinProps {
  binList: BinUrl[];
  setBinList: (binList: BinUrl[]) => void;
}

const Bin = ({ binList, setBinList }: BinProps) => {
  const [requests, setRequests] = useState<RequestData[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  const params = useParams();

  const redirectHome = (e: React.MouseEvent) => {
    e.preventDefault();
    navigate('/home');
  };

  useEffect(() => {
    const loadRequests = async () => {
      if (params.bin_url) {
        try {
          const data = await service.getAllRequests(params.bin_url);
          setRequests(data.slice().reverse());
        } catch (err) {
          console.error('Failed to load requests:', err);
          if (err instanceof Error) {
            alert(`Error loading requests: ${err.message}`);
          }
        } finally {
          setIsLoading(false);
        }
      }
    };
    loadRequests();
  }, [params.bin_url]);

  if (isLoading) {
    return (
      <>
        <header>
          <h2 onClick={redirectHome}>Vor<em>tex</em></h2>
        </header>
        <main>
          <p>Loading requests...</p>
        </main>
      </>
    );
  }

  return (
    <>
      <header>
        <h2 onClick={redirectHome}>Vor<em>tex</em></h2>
        <Options
          setRequests={setRequests}
          bin={params.bin_url || ''}
          binList={binList}
          setBinList={setBinList}
        />
      </header>

      <main>
        <div className='bin-data'>
          <h1>Whirl: {params.bin_url}</h1>
          <p className='request-count'>Requests: {requests.length}</p>
          <p>
            Requests are collected at <kbd>{`${baseUrl}/${params.bin_url}`}</kbd>
            <CopyURLSpan url={params.bin_url || ''} />
          </p>
        </div>

        <ol>
          {requests.map(request =>
            <Request key={request.timestamp} data={request} />
          )}
        </ol>
      </main>
    </>
  )
};

interface CopyURLSpanProps {
  url: string;
}

const CopyURLSpan = ({ url }: CopyURLSpanProps) => {
  const [isCopied, setIsCopied] = useState(false);

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(`${baseUrl}/${url}`);
      setIsCopied(true);
      setTimeout(() => setIsCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  const iconSrc = isCopied ? checkboxIcon : clipboardIcon;
  const altText = isCopied ? 'Copied' : 'Copy';

  return (
    <span onClick={copyToClipboard} title={altText}>
      <img id={isCopied ? 'checkbox' : 'clipboard'} src={iconSrc} alt={altText} />
    </span>
  );
};

export default Bin;
