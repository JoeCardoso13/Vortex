import { useNavigate } from "react-router-dom";
import service from '../services/requestbin_service';
import type { BinUrl, RequestData } from "../types";

interface OptionsProps {
  setRequests: (requests: RequestData[]) => void;
  bin: string;
  binList: BinUrl[];
  setBinList: (binList: BinUrl[]) => void;
}

const Options = ({ setRequests, bin, binList, setBinList }: OptionsProps) => {
  const navigate = useNavigate();

  const handleBurn = () => {
    service.deleteAllRequests(bin);
    setRequests([]);
  };

  const handleDelete = () => {
    service.deleteBin(bin);
    setRequests([]);
    setBinList(binList.filter(b => b !== bin));
    
    navigate('/home');
  };

  return (
    <div className='options'>
      <button className='burn-button' type='button' onClick={handleBurn}>Burn</button>
      <button className='delete-button' type='button' onClick={handleDelete}>Delete</button>
    </div>
  );
};

export default Options;