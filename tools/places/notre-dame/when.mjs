// The five dates: 'choir' 1182, 'complete' 1258, 'mother' 1455, 'fire' 2019, 'after' today. What the dates share is asked here.
export const modern = p => p === 'fire' || p === 'after'; // the city of our time round the church
export const whole = p => p === 'mother' || modern(p);     // both fronts of the transept and the chapels are finished
export const old = p => p === 'choir';
