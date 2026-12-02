+++
id = "2026-12-02-lending-windows"
title = "How can Rust lend you overlapping windows?"
date = 2026-12-02
category = "Programming languages"
difficulty = "Advanced"
tags = ["Rust", "Borrowing", "Iterators"]
summary = "Two adjacent windows share a slot. A Rust iterator lets you keep its previous result, so returning overlapping mutable views needs a different contract. Follow the overlap and check that contract with the compiler."
+++

Three bins hold 8, 3 and 0 units. A stockroom script walks left to right, visiting pairs of neighboring bins. At each pair it transfers any stock above five from the left bin to its neighbor. It needs two mutable slots at each step. Rust already has a method for walking neighboring pairs by shared reference, `windows(2)`, and one for visiting mutable elements, `iter_mut()`. Where is the method that does both?

The snag is the middle bin. The first step needs exclusive access to bins A and B. The next needs it to B and C. The script runs the steps one at a time, so this is perfectly safe in principle. But an API has to express that the first step's access ends before the second begins. An ordinary Rust iterator gives the caller more freedom than that.

![The first loan covers A and B with stock 8, 3, 0. The next covers B and C with stock 5, 6, 0. Bin B appears inside both outlines, on successive rows. The final stock is 5, 5, 1.](../../assets/diagrams/lending-windows.svg)

Each outlined pair shows the stock just before that loan's transfer. The first transfer moves three units into B. The next step sees B's new stock of six and moves one unit into C. In this pass, C can receive stock but never passes it on.

## What an iterator lets you keep

Consider the signature of the standard iterator's stepping method.

```rust
fn next(&mut self) -> Option<Self::Item>
```

The call mutably borrows the iterator so it can advance its state. The result type is `Self::Item`, chosen once for the iterator type. If that item contains a reference, its lifetime can depend on a lifetime already carried by the iterator type. The signature gives it no way to depend on the fresh `&mut self` borrow at this call. A caller is free to keep one result while asking for another. `collect()` relies on that freedom to gather results into a container.

That works for shared windows. Collecting the windows of `[8, 3, 0]` gives two shared slice references, to `[8, 3]` and `[3, 0]`. Two shared references can cover the same middle slot. It also works for `iter_mut()` because the iterator gives away access to a different slot on each step. A caller can keep the mutable reference to A when it asks for the one to B. The same reasoning allows `chunks_mut(2)` to yield disjoint chunks, which here would be A–B and then C on its own.

Now imagine `Item` is a mutable slice and the next step returns an overlapping pair. Keeping both items would grant exclusive access to B through two live references. Even if our script never collects anything, the standard trait promises enough to let another caller do just that. The problem lies in the contract at the call site, before any stock is moved.

## Put the step lifetime in the result

A concrete cursor could have an inherent method that returns `Option<&mut [T]>` borrowed from `&mut self`. To describe this for many cursors with different result types, use a trait with a *generic associated type*. Here the lifetime parameter `'step` lets the associated type depend on the borrow for this particular call.

```rust
trait Lender {
    type Loan<'step>
    where
        Self: 'step;

    fn advance<'step>(&'step mut self) -> Option<Self::Loan<'step>>;
}
```

The `where Self: 'step` bound says the cursor's type must be valid for the duration of the loan. In this example the cursor holds the original `&mut [T]`. Its implementation chooses `&'step mut [T]` for `Loan<'step>`. That gives the caller a shorter reborrow of the backing slice, limited by the current borrow of the cursor. On a successful step the cursor lends a pair and increments its start position by one. If fewer than two elements remain, it returns `None`. The implementation uses ordinary checked slicing.

The distinction is visible in the loop. While the body uses `pair`, it holds the current loan. Once that use ends, it can borrow the cursor again.

```rust
while let Some(pair) = cursor.advance() {
    forward_excess(pair);
}
```

What if you save the first result, ask for a second and then print both?

```rust
let first = cursor.advance().unwrap();
let second = cursor.advance().unwrap();
println!("Both windows: {first:?} and {second:?}");
```

Printing `first` keeps the first borrow live across the second call. The compiler rejects the second mutable borrow of the cursor using the lifetime on the returned reference alone. If the print uses only `first` and happens **before** the second call, the first borrow can end at that use, even though the variable is still in scope.

A trade-off shows up in the loop syntax. Rust's `for` loop gets an iterator through `IntoIterator` and then steps with the standard `Iterator::next`. The `while let` loop above calls the custom `advance` method directly. For a local algorithm over a single slice, a loop over start indices can also take and use each pair in turn. The trait is useful when the caller should be able to stop early or choose what to do with each loan without knowing how the cursor finds the next pair.

## Predict the right-to-left pass

Start again from `[8, 3, 0]`. Visit B–C first, then A–B. Each visit still transfers stock from the lower index to the higher one. What remains in the three bins after this single pass?

<details>
<summary>Show the resulting stock</summary>
<p>The result is <code>[5, 6, 0]</code>. B has only three units when B–C is visited, so that visit moves nothing. A later sends three units into B, and the pass has already used up its chance to move stock from B to C. The borrow contract makes each visit safe. The order still determines which writes the next visit can see.</p>
</details>

If your caller needs to keep both results, ask what it needs from them. It could keep owned snapshots or computed values, such as each pair's transfer amount. Those results can survive another step because they carry no reference into the cursor. A snapshot captures the stock at a particular moment, so a caller inspecting it later will see the saved values even after the live bins change.

## Try the compiler check

Save [the Rust experiment](../../experiments/2026/12/lending-windows.rs) as `lending-windows.rs`. Run the following with Rust 1.65 or newer, which supports the generic associated type used here. The program needs only the standard library.

```sh
rustc --edition=2021 lending-windows.rs -o lending-windows
./lending-windows
```

The experiment first collects shared windows and then collects disjoint mutable elements. Its left-to-right run prints the two loans as `[8, 3] -> [5, 6]` and `[6, 0] -> [5, 1]`, and asserts the final stock `[5, 5, 1]`. The right-to-left run uses indices and asserts `[5, 6, 0]`.

Compile the same file with the optional block that tries to print both mutable windows together.

```sh
rustc --edition=2021 --cfg keep_both lending-windows.rs -o keep-both
```

On Rust 1.95.0, compilation stops with error `E0499` at the second call to `advance()`. The diagnostic points to the print as the later use of the first borrow. These examples check the API contract and the order of updates. They measure no performance difference between lending and indexing.

## Further reading

- [Rust standard library slice documentation](https://doc.rust-lang.org/stable/std/primitive.slice.html#method.windows) describes overlapping shared windows and why their mutable counterpart needs a different interface. It also describes disjoint mutable chunks.
- The standard library documents the signatures of [Iterator::next](https://doc.rust-lang.org/std/iter/trait.Iterator.html#tymethod.next) and [IterMut's item type](https://doc.rust-lang.org/std/slice/struct.IterMut.html#associatedtype.Item).
- The Rust Types Team's [generic associated types stabilization post](https://blog.rust-lang.org/2022/10/28/gats-stabilization/) uses a lending iterator to motivate the feature. The Rust Reference specifies [the bounds on generic associated types](https://doc.rust-lang.org/reference/items/associated-items.html#required-where-clauses-on-generic-associated-types) and [how a for loop calls Iterator::next](https://doc.rust-lang.org/reference/expressions/loop-expr.html#iterator-loops).
