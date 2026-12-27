
const celebrations = [
    {
        id: 'christmas',
        name: 'Christmas',
        start: [12, 24],
        end: [12, 26],
    },
    {
        id: 'new-year',
        name: 'New Year',
        start: [12, 31],
        end: [1, 2],
    },
    {
        id: 'republic-day',
        name: 'Republic Day',
        start: [1, 26],
        end: [1, 26],
    },
    {
        id: 'independence-day',
        name: 'Independence Day',
        start: [8, 15],
        end: [8, 15],
    },
    {
        id: 'gandhi-jayanti',
        name: 'Gandhi Jayanti',
        start: [10, 2],
        end: [10, 2],
    },
]

export function getCelebrationTheme(date = new Date()) {
    const month = date.getMonth() + 1
    const day = date.getDate()

    const celebration = celebrations.find(({ start, end }) => {
        const [startMonth, startDay] = start
        const [endMonth, endDay] = end

        const current = month * 100 + day
        const from = startMonth * 100 + startDay
        const to = endMonth * 100 + endDay

        return from <= to
            ? current >= from && current <= to
            : current >= from || current <= to
    })

    if (celebration) {
        return {
            id: celebration.id,
            name: celebration.name,
            active: true,
        }
    }

    return {
        id: 'normal',
        name: 'EnterpriseIQ',
        active: false,
    }
}
