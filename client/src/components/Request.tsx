import { useState } from "react";
import type { RequestData, VisibilityState } from "../types";
import clockIcon from '../assets/clock.svg';
import calendarIcon from '../assets/calendar.svg';

interface RequestProps {
  data: RequestData;
}

const Request = ({ data }: RequestProps) => {
  const [visibility, setVisibility] = useState<VisibilityState>({
    headers: 'hidden',
    body: 'hidden',
    queryParams: 'hidden'
  });

  const toggleVisibility = (prop: keyof VisibilityState) => {
    const newStatus = visibility[prop] === 'visible' ? 'hidden' : 'visible';

    setVisibility({
      ...visibility,
      [prop]: newStatus,
    });
  };

  return (
    <li>
      <dl className={data.method.toLowerCase()}>
        <div className='left-request-info'>
          <Method data={data.method} />
          <TimeStamp data={data.timestamp} />
        </div>
        <div className='right-request-info'>
          <Path data={data.path} />
          <Headers
            data={data.headers}
            visibility={visibility}
            toggleVisibility={toggleVisibility} />
          <Body
            data={data.body}
            visibility={visibility}
            toggleVisibility={toggleVisibility} />
          <QueryParams
            data={data.query_params}
            visibility={visibility}
            toggleVisibility={toggleVisibility} />
        </div>
      </dl>
    </li>
  );
};

interface MethodProps {
  data: string;
}

const Method = ({ data }: MethodProps) => {
  return (
    <dt className='method'>[{data}]</dt>
  );
};

interface TimeStampProps {
  data: string;
}

const TimeStamp = ({ data }: TimeStampProps) => {
  const [date, time] = [data.slice(0, 10), data.slice(11, 19)];

  return (
    <>
      <dt className='time'><img id='clock' src={clockIcon} alt="Clock" /> {time}</dt>
      <dt className='date'><img id='calendar' src={calendarIcon} alt="Calendar" /> {date}</dt>
    </>
  );
};

interface PathProps {
  data: string;
}

const Path = ({ data }: PathProps) => {
  return (
    <dt className='path'>{data}</dt>
  )
};

interface HeadersProps {
  data: Record<string, string>;
  visibility: VisibilityState;
  toggleVisibility: (prop: keyof VisibilityState) => void;
}

const Headers = ({ data, visibility, toggleVisibility }: HeadersProps) => {
  return (
    <dt>
      <button type='button' onClick={() => toggleVisibility('headers')}>Headers</button>
      <pre className={visibility.headers}>
        <ul>
          {Object.entries(data).map((pair, idx) =>
            <li key={idx}>{pair[0]}: {pair[1]}</li>
          )}
        </ul>
      </pre>
    </dt>
  );
};

interface BodyProps {
  data?: unknown;
  visibility: VisibilityState;
  toggleVisibility: (prop: keyof VisibilityState) => void;
}

const Body = ({ data, visibility, toggleVisibility }: BodyProps) => {
  if (data) {
    return (
      <dt>
        <button type='button' onClick={() => toggleVisibility('body')}>Body</button>
        <pre className={visibility.body}>
          {JSON.stringify(data)}
        </pre>
      </dt>
    );
  }
};

interface QueryParamsProps {
  data: Record<string, string>;
  visibility: VisibilityState;
  toggleVisibility: (prop: keyof VisibilityState) => void;
}

const QueryParams = ({ data, visibility, toggleVisibility }: QueryParamsProps) => {
  if (Object.values(data).length) {
    return (
      <dt>
        <button type='button' onClick={() => toggleVisibility('queryParams')}>Query Parameters</button>
        <pre className={visibility.queryParams}>
        <ul>
          {Object.entries(data).map((pair, idx) =>
            <li key={idx}>{pair[0]}: {pair[1]}</li>
          )}
        </ul>
        </pre>
      </dt>
    );
  }
};

export default Request;
