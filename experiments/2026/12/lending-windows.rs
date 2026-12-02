trait Lender {
    type Loan<'step>
    where
        Self: 'step;

    fn advance<'step>(&'step mut self) -> Option<Self::Loan<'step>>;
}

struct AdjacentPairs<'data, T> {
    values: &'data mut [T],
    start: usize,
}

impl<T> Lender for AdjacentPairs<'_, T> {
    type Loan<'step>
        = &'step mut [T]
    where
        Self: 'step;

    fn advance<'step>(&'step mut self) -> Option<Self::Loan<'step>> {
        let start = self.start;
        let pair = self.values.get_mut(start..)?.get_mut(..2)?;
        self.start += 1;
        Some(pair)
    }
}

fn forward_excess(pair: &mut [i32]) {
    let excess = (pair[0] - 5).max(0);
    pair[0] -= excess;
    pair[1] += excess;
}

fn main() {
    let bins = [8, 3, 0];
    let shared: Vec<&[i32]> = bins.windows(2).collect();
    assert_eq!(shared, [&[8, 3][..], &[3, 0][..]]);
    println!("Shared windows: {shared:?}");

    let mut separate = bins;
    let mut items: Vec<&mut i32> = separate.iter_mut().collect();
    *items[0] -= 3;
    *items[1] += 3;
    assert_eq!(separate, [5, 6, 0]);
    println!("Collected distinct elements: {separate:?}");

    let mut left_to_right = bins;
    let mut cursor = AdjacentPairs {
        values: &mut left_to_right,
        start: 0,
    };

    #[cfg(keep_both)]
    {
        let first = cursor.advance().unwrap();
        let second = cursor.advance().unwrap();
        println!("Both windows: {first:?} and {second:?}");
    }

    while let Some(pair) = cursor.advance() {
        print!("Lent {pair:?}");
        forward_excess(pair);
        println!(" -> {pair:?}");
    }
    assert_eq!(left_to_right, [5, 5, 1]);
    println!("Left to right: {left_to_right:?}");

    let mut right_to_left = bins;
    for start in (0..right_to_left.len().saturating_sub(1)).rev() {
        forward_excess(&mut right_to_left[start..start + 2]);
    }
    assert_eq!(right_to_left, [5, 6, 0]);
    println!("Right to left: {right_to_left:?}");
}
