import { useEffect, useState } from "react";
import service from "../services/requestbin_service";
import { Link, useNavigate } from "react-router-dom";
import type { BinUrl } from "../types";

interface HomeProps {
  binList: BinUrl[];
  setBinList: (binList: BinUrl[]) => void;
}

const Home = ({ binList, setBinList }: HomeProps) => {
  const [newUrl, setNewUrl] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const loadData = async () => {
      try {
        const [bins, generatedUrl] = await Promise.all([
          service.getAllBins(),
          service.generateBin()
        ]);
        setBinList(bins.flat());
        setNewUrl(generatedUrl);
      } catch (err) {
        console.error('Failed to load data:', err);
        if (err instanceof Error) {
          alert(`Error loading data: ${err.message}`);
        }
      } finally {
        setIsLoading(false);
      }
    };
    loadData();
  }, [setBinList]);
  
  const handleFormSubmission = async (formData: FormData) => {
    try {
      const newUrl = formData.get('new_url') as string;
      const newBin = await service.createBin(newUrl);

      setBinList([...binList, newBin]);

      alert(`${newBin} whirl has been created!`);
      navigate(`/whirl/${newBin}`);
    } catch (err) {
      if (err instanceof Error) {
        alert(err.message);
      }
    }
  };

  const redirectHome = (e: React.MouseEvent) => {
    e.preventDefault();
    navigate('/home');
  };
  
  if (isLoading) {
    return (
      <>
        <header>
          <h2 onClick={redirectHome}>Vor<em>tex</em></h2>
        </header>
        <main>
          <p>Loading...</p>
        </main>
      </>
    );
  }

  return (
    <>
      <header>
      <h2 onClick={redirectHome}>Vor<em>tex</em></h2>
      </header>

      <main>
        <div className='home-flex'>
          <NewBinForm
            onFormSubmission={handleFormSubmission}
            newUrl={newUrl}
            setNewUrl={setNewUrl}
          />
          <Bins binList={binList} />
        </div>
      </main>
    </>
  );
};

interface NewBinFormProps {
  onFormSubmission: (formData: FormData) => Promise<void>;
  newUrl: string;
  setNewUrl: (url: string) => void;
}

const NewBinForm = ({ onFormSubmission, newUrl, setNewUrl }: NewBinFormProps) => {
  const handleFormUrlChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setNewUrl(e.target.value);
  };

  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    onFormSubmission(formData);
  };

  return (
    <div className='new_bin_form'>
      <form onSubmit={handleSubmit}>
        <h1>New Whirl</h1>
        <p>Click the button below to create a new whirl!</p>
        <label htmlFor='new_url'>http://localhost:5173/whirl/</label>
        <input
          id='new_url'
          name='new_url'
          className='new_url'
          value={newUrl}
          onChange={handleFormUrlChange}
          required
          ></input>
        <button>Create!</button>
      </form>
    </div>     
  );
};  

interface BinsProps {
  binList: BinUrl[];
}

const Bins = ({ binList }: BinsProps) => {
  return (
    <div className='bin_list'>
      <div><h3>Available Whirls:</h3></div>
      <div className='bin_list_items'>
        <ul>
          {binList.map((binUrl, idx) => {
            return (
              <li key={idx}>
                <Link to={`/whirl/${binUrl}`} className='bin_list_link'>{binUrl}</Link>
              </li>
            )
          })}
        </ul>
      </div>
    </div>
  );
};

export default Home;
