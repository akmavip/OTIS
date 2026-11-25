"""Entry point of OTIS_CULLING (source run and packaged Windows executable)."""
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    from otis_culling.app import main
    raise SystemExit(main())
