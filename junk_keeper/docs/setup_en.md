# Junk Keeper Setup Guide

There is no client for Junk Keeper.

## Example configuration

```yaml
Junk Keeper:

    # Sets the baseline rate for excluding locations based on
    # useless items contributed to the item pool.
    # At 75, there will be 75 locations excluded for every
    # 100 useless items contributed to the item pool.
    junk_keep_percentage: 75

    junk_keep_slot_exceptions:
        # Configuring a slot name here overrides the percentage
        # set in junk_keep_percentage. So in this case the
        # slot "some_slot_name" will have 90 locations excluded
        # for every 100 useless items it contributes to the item pool.
        some_slot_name: 90

        # Setting the percentage to zero means that no locations
        # will be excluded.
        some_other_slot: 0
```

## I only want to junk keep one slot

```yaml
Junk Keeper:
    junk_keep_percentage: 0
    junk_keep_slot_exceptions:
        that_slot: 75
```
